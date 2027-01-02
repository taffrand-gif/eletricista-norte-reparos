#!/usr/bin/env python3
"""Scan des liens internes ENR (modèle de routage Vercel de la production).

Population : fichiers suivis par git (HEAD) sous client/public, moins .vercelignore.
Modèle, dans l'ordre de production :
  1. cleanUrls : /x.html -> 308 /x ;
  2. redirects de vercel.json (sans has/missing), chaînes internes suivies 5 sauts ;
  3. fichiers : /x -> x.html, /d/ -> d/index.html ; / = home.html (spa-entry-rename) ;
  4. rewrites de vercel.json ; la dernière `/(.*)` -> /api/404 applique la liste
     blanche data/valid-routes.json (réplique de isReactRoute() d'api/404.js) ;
  5. sinon 404.
Sont scannés : tous les <a href> des pages servies, les destinations des
redirections 301/302/307/308 internes et tous les <link rel="canonical">.
Sortie : JSON + résumé (cibles cassées distinctes, pages, codes).
Usage : python3 scan_enr_links.py --root WT [--out OUT.json]
"""
import fnmatch
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit

HOSTS = ("eletricista-norte-reparos.pt",)
SKIP_SCHEME = ("mailto:", "tel:", "javascript:", "#", "data:", "whatsapp:", "sms:", "ftp:")
ASSET_RX = re.compile(r"\.(png|jpe?g|webp|svg|pdf|xml|txt|ico|css|js|mjs|json|avif|gif|mp4|woff2?|webmanifest|manifest)$", re.I)
REDIRECT_OK = (301, 302, 307, 308)


def ptr(src):
    out, i = "", 0
    while i < len(src):
        m = re.match(r":(\w+)(\*|\+|\?)?", src[i:])
        if m:
            out += f"(?P<{m.group(1)}>.*)" if m.group(2) in ("*", "+") else f"(?P<{m.group(1)}>[^/]+?)"
            i += m.end()
            continue
        if src[i] == "(":
            j = src.index(")", i)
            out += "(" + src[i + 1:j] + ")"
            i = j + 1
            continue
        if src[i] == "\\" and i + 1 < len(src):
            out += re.escape(src[i + 1])
            i += 2
            continue
        out += re.escape(src[i])
        i += 1
    return re.compile("^" + out + "/?$")


def subst(dest, m):
    d = dest
    for k, v in m.groupdict().items():
        d = d.replace(":" + k, v or "")
    for n, g in enumerate(m.groups(), 1):
        d = d.replace(f"${n}", g or "")
    return d


def load_ignore(path):
    if not os.path.exists(path):
        return []
    return [l.strip() for l in open(path, encoding="utf-8") if l.strip() and not l.startswith("#")]


def is_served(rel, pats):
    for pat in pats:
        if pat.startswith("/"):
            q = pat[1:].rstrip("/")
            if rel == q or rel.startswith(q + "/") or fnmatch.fnmatchcase(rel, pat[1:]):
                return False
        else:
            parts = rel.split("/")
            if fnmatch.fnmatchcase(rel, pat) or any(fnmatch.fnmatchcase(p, pat) for p in parts):
                return False
    return True


def tracked(root):
    out = subprocess.run(["git", "-c", "core.quotepath=false", "-C", root, "ls-tree", "-r", "-z", "--name-only", "HEAD"],
                         capture_output=True, check=True)
    return [p for p in out.stdout.decode("utf-8").split("\0") if p]


class Whitelist:
    """Réplique de isReactRoute() d'api/404.js."""

    def __init__(self, root):
        f = os.path.join(root, "data/valid-routes.json")
        if not os.path.exists(f):  # site sans fonction api/404 (CU, EU)
            R = {"static": [], "services": [], "cities": [], "freguesias": []}
        else:
            R = json.load(open(f, encoding="utf-8"))
        self.statics = set(R["static"])
        self.services = set(R["services"])
        self.cities = set(R["cities"])
        self.freg = dict(f.split("|") for f in R["freguesias"])

    def ok(self, path):
        if path in self.statics:
            return True
        seg = path.lstrip("/")
        if "/" in seg:
            return False
        if seg in self.cities:
            return True
        parts = seg.split("-")
        if len(parts) < 2:
            return False
        for i in range(1, len(parts)):
            head = "-".join(parts[:i])
            tail = parts[i:]
            if head not in self.services:
                continue
            a = "-".join(tail)
            if a in self.cities:
                return True
            if len(tail) >= 2 and self.freg.get(tail[0]) == "-".join(tail[1:]):
                return True
        return False


class Vercel:
    def __init__(self, root, served):
        self.served = served
        v = json.load(open(os.path.join(root, "vercel.json"), encoding="utf-8"))
        self.clean = bool(v.get("cleanUrls"))
        self.redirects = [(ptr(r["source"]), r["destination"],
                           r.get("statusCode") or (308 if r.get("permanent", True) else 307), r["source"])
                          for r in v.get("redirects", []) if not r.get("has") and not r.get("missing")]
        self.rewrites = [(ptr(r["source"]), r["destination"])
                         for r in v.get("rewrites", []) if not r.get("has") and not r.get("missing")]
        self.wl = Whitelist(root)

    def fs(self, path):
        p = unquote(path).lstrip("/")
        cand = [p, p + ".html", p + "/index.html"] if p else ["home.html", "index.html"]
        for c in cand:
            if c in self.served:
                return c
        return None

    def route(self, path):
        path = path.rstrip("/") or "/"
        if self.clean and path.endswith(".html") and path != "/":
            return 308, path[:-5]
        for rx, dest, code, _ in self.redirects:
            m = rx.match(path)
            if m:
                d = subst(dest, m)
                if code in REDIRECT_OK and (urlsplit(d).path.rstrip("/") or "/") == path and not urlsplit(d).netloc:
                    break  # self-redirect 3xx only; 410/404 self-redirect = page gone
                return code, d
        f = self.fs(path)
        if f:
            return 200, f
        for rx, dest in self.rewrites:
            m = rx.match(path)
            if m:
                d = subst(dest, m)
                if d.startswith("/api/"):
                    return (200, "api/404:whitelist") if self.wl.ok(path) else (404, None)
                f = self.fs(urlsplit(d).path)
                if f:
                    return 200, f
        return 404, None

    def resolve(self, p, hops=0):
        code, x = self.route(p)
        if code in REDIRECT_OK and hops < 5:
            u = urlsplit(x)
            loc = u.path.rstrip("/") or "/"
            if u.netloc and not u.netloc.endswith(HOSTS):
                return p, code
            if loc == (p.rstrip("/") or "/"):
                return p, (200 if self.fs(p) else 404)
            return self.resolve(loc, hops + 1)
        return p, code


class Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            for k, v in attrs:
                if k == "href" and v is not None:
                    self.hrefs.append(v.strip())


def page_url(rel):
    p = rel[len("client/public"):]
    return p if p else "/"


def norm(href, cur):
    if not href or href.lower().startswith(SKIP_SCHEME):
        return None
    u = urlsplit(urljoin("https://" + HOSTS[0] + cur, href))
    if u.netloc and not u.netloc.endswith(HOSTS):
        return None
    p = unquote(u.path)
    if p.startswith(("/api/", "/r/")) or ASSET_RX.search(p):
        return None
    return p or "/"


CANON_RX = re.compile(r'<link\s+rel="canonical"\s+href="([^"]+)"', re.I)


def main(argv):
    root = os.path.abspath(argv[argv.index("--root") + 1]) if "--root" in argv else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    out = argv[argv.index("--out") + 1] if "--out" in argv else None
    base = next((os.path.join(root, argv[i + 1]) for i, a in enumerate(argv) if a in ("--baseline", "--write-baseline") and i + 1 < len(argv)), None)
    pats = load_ignore(os.path.join(root, ".vercelignore"))
    files = [f for f in tracked(root) if f.startswith("client/public/") and is_served(f, pats)]
    files = [f for f in files if os.path.isfile(os.path.join(root, f))]
    v = Vercel(root, {f[len("client/public/"):] for f in files})
    pages = [f for f in files if f.lower().endswith(".html")]
    cache, issues, n = {}, [], 0
    for _rx, dest, code, src in v.redirects:
        if code not in REDIRECT_OK:
            continue
        u = urlsplit(dest)
        if u.netloc and not u.netloc.endswith(HOSTS):
            continue
        p = unquote(u.path).rstrip("/") or "/"
        if p not in cache:
            cache[p] = v.resolve(p)
        if cache[p][1] != 200:
            issues.append({"page": "vercel.json", "href": f"redirect {src} {code}", "target": p, "code": cache[p][1]})
    for rel in pages:
        txt = open(os.path.join(root, rel), encoding="utf-8", errors="replace").read()
        cur = page_url(rel)
        if v.resolve(re.sub(r"\.html$", "", cur))[1] != 200:
            continue  # retired page (410/404): not served
        for href in CANON_RX.findall(txt):
            p = unquote(urlsplit(href).path).rstrip("/") or "/"
            if p not in cache:
                cache[p] = v.resolve(p)
            if cache[p][1] != 200:
                issues.append({"page": rel, "href": "canonical", "target": p, "code": cache[p][1]})
        h = Links()
        h.feed(txt)
        for href in h.hrefs:
            t = norm(href, cur)
            if t is None:
                continue
            n += 1
            if t not in cache:
                cache[t] = v.resolve(t)
            if cache[t][1] != 200:
                issues.append({"page": rel, "href": href, "target": t, "code": cache[t][1]})
    tg = defaultdict(lambda: Counter())
    for i in issues:
        tg[i["target"]][i["code"]] += 1
    codes = Counter()
    for t, c in tg.items():
        codes[max(c)] += 1
    res = {
        "root": root, "head": subprocess.run(["git", "-C", root, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
        "pages": len(pages), "liens": n,
        "cibles_cassees": len(tg), "occurrences": len(issues),
        "codes": dict(codes),
        "cibles": {t: {"code": max(c), "occ": sum(c.values())} for t, c in sorted(tg.items())},
        "issues": issues,
    }
    print(f"{res['pages']} pages servies, {n} liens internes, {len(tg)} cibles cassées, {len(issues)} occurrences, codes {dict(codes)}")
    by_code = defaultdict(list)
    for t, c in tg.items():
        by_code[max(c)].append(t)
    for c in sorted(by_code):
        print(f"  {c}: {len(by_code[c])} ex {by_code[c][:8]}")
    if out:
        json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("->", out)
    if base is None:
        return
    keys = sorted({f"{i['page']}|{i['target']}" for i in issues})
    if "--write-baseline" in argv:
        json.dump({"_note": "Liens internes cassés connus ENR (ratchet : ne peut que diminuer ; régénérer après correction).", "entries": keys},
                  open(base, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"check_links_enr: baseline écrite, {len(keys)} entrée(s) -> {base}")
        return 0
    known = set(json.load(open(base, encoding="utf-8"))["entries"])
    new_ = [k for k in keys if k not in known]
    print(f"check_links_enr: {len(keys) - len(new_)} toléré(s) par la baseline, {len(new_)} hors baseline")
    for k in new_[:40]:
        print("   ", k)
    return 1 if new_ else 0


def selftest():
    import shutil
    import tempfile
    d = tempfile.mkdtemp()
    def w(rel, text):
        pth = os.path.join(d, rel)
        os.makedirs(os.path.dirname(pth), exist_ok=True)
        open(pth, "w", encoding="utf-8").write(text)
    w("client/public/home.html", '<a href="/ok">a</a><a href="/gone">b</a><a href="/elec-x">c</a>')
    w("client/public/ok.html", '<a href="/">o</a>')
    w("client/public/gone.html", '<a href="/gone">self</a><a href="/dead">d</a>')
    w("data/valid-routes.json", '{"static": [], "services": [], "cities": [], "freguesias": []}')
    json.dump({"cleanUrls": True, "redirects": [
        {"source": "/gone", "destination": "/gone", "statusCode": 410},
        {"source": "/ok", "destination": "/ok", "statusCode": 301}],
        "rewrites": [{"source": "/(.*)", "destination": "/api/404"}]},
        open(os.path.join(d, "vercel.json"), "w"))
    open(os.path.join(d, ".vercelignore"), "w").close()
    subprocess.run(["git", "init", "-q", d], check=True)
    g = ["git", "-C", d, "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run(g + ["add", "-A"], check=True)
    subprocess.run(g + ["commit", "-qm", "a"], check=True)
    b = os.path.join(d, "bl.json")
    rc0 = main(["x", "--root", d, "--write-baseline", b])
    rc1 = main(["x", "--root", d, "--baseline", b])
    res = json.load(open(b))["entries"]
    checks = {
        "410 self-redirect détecté (gone.html présent)": "client/public/home.html|/gone" in res,
        "liens de la page 410 non scannés": "client/public/gone.html|/dead" not in res,
        "301 self-redirect non cassé": "client/public/home.html|/ok" not in res,
        "baseline -> exit 0": rc1 == 0,
    }
    w("client/public/new.html", '<a href="/nouveau-casse">n</a>')
    subprocess.run(g + ["add", "-A"], check=True)
    subprocess.run(g + ["commit", "-qm", "b"], check=True)
    rc2 = main(["x", "--root", d, "--baseline", b])
    checks["nouveau cassé -> exit 1"] = rc2 == 1
    shutil.rmtree(d)
    for k, ok in checks.items():
        print("  OK " if ok else "  FAIL", k)
    print("SELFTEST", "PASS" if all(checks.values()) else "FAIL")
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    sys.exit(main(sys.argv) or 0)
