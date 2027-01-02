#!/usr/bin/env python3
"""Correcteur idempotent des liens internes ENR cassés (lot 2027-01-02).

Règles (aucune invention : toute cible remplacée est vérifiée 200 par le modèle
Vercel de scripts/ci/check_links_enr.py) :
  1. /elec-<x> et /elec-urgente-<x> -> /eletricista-<x> si servi 200 ;
  2. slug accentué (/eletricista-<x> avec diacritiques) -> équivalent ASCII si servi 200 ;
  3. sinon le <a> est délié (balise retirée, texte conservé) : localités hors zone servie,
     pages 410, liens solaires Tavora, /urgencias/*.html, /eletricista-:city littéral.
Usage : python3 scripts/fix_liens_enr_20270102.py [--check|--apply] [--root DIR]
"""
from collections import defaultdict, Counter
import os
import re
import sys
import unicodedata
from urllib.parse import urlsplit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ci import check_links_enr as G  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML_HREF = re.compile(r'href="([^"]*)"', re.I)


def ascii_slug(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


def candidates(path):
    p = path.rstrip("/")
    m = re.match(r"^/elec-(?:urgente-)?(.+)$", p)
    if m:
        yield "/eletricista-" + m.group(1)
    a = ascii_slug(p)
    if a != p:
        yield a


def fix_href(href, cache):
    if not href or href.lower().startswith(G.SKIP_SCHEME):
        return None
    u = urlsplit(href)
    if u.netloc and not u.netloc.endswith(G.HOSTS):
        return None
    path = u.path
    if not path.startswith("/") or G.ASSET_RX.search(path):
        return None
    if path not in cache:
        cache[path] = G_VERCEL.resolve(path)[1]
    if cache[path] == 200:
        return None
    for c in candidates(path):
        if c not in cache:
            cache[c] = G_VERCEL.resolve(c)[1]
        if cache[c] == 200:
            return ("repoint", href.replace(path, c, 1), c)
    return ("unwrap", None, path)


def process(text, cache, stats):
    i = 0
    while True:
        m = HTML_HREF.search(text, i)
        if not m:
            return text
        r = fix_href(m.group(1), cache)
        if not r:
            i = m.end()
            continue
        kind, new, key = r
        if kind == "repoint":
            stats["repoint"][key] += 1
            s0 = m.start(1)
            text = text[:s0] + new + text[s0 + len(m.group(1)):]
            i = s0 + len(new)
            continue
        start = text.rfind("<a", 0, m.start())
        gt = text.rfind(">", 0, m.start())
        end = text.find("</a>", m.end())
        if start == -1 or start < gt or end == -1:
            i = m.end()
            continue
        stats["unwrap"][key] += 1
        text = text[:start] + text[m.end():end] + text[end + 4:]
        i = start


def main(argv):
    apply = "--apply" in argv
    root = argv[argv.index("--root") + 1] if "--root" in argv else ROOT
    pats = G.load_ignore(os.path.join(root, ".vercelignore"))
    files = [f for f in G.tracked(root) if f.startswith("client/public/") and G.is_served(f, pats)]
    files = [f for f in files if os.path.isfile(os.path.join(root, f))]
    global G_VERCEL
    G_VERCEL = G.Vercel(root, {f[len("client/public/"):] for f in files})
    cache = {}
    tot = {"repoint": defaultdict(int), "unwrap": defaultdict(int)}
    changed = []
    for rel in files:
        if not rel.lower().endswith(".html"):
            continue
        p = os.path.join(root, rel)
        t = open(p, encoding="utf-8").read()
        st = {"repoint": defaultdict(int), "unwrap": defaultdict(int)}
        u = process(t, cache, st)
        if u != t:
            changed.append(rel)
            for k in tot:
                for key, c in st[k].items():
                    tot[k][key] += c
            if apply:
                open(p, "w", encoding="utf-8").write(u)
    rep = sum(tot["repoint"].values()); unw = sum(tot["unwrap"].values())
    print(f"{len(changed)} page(s) à corriger ; {rep} repointage(s) vers cibles 200 ; {unw} déliage(s)")
    top = sorted(tot["unwrap"].items(), key=lambda kv: -kv[1])[:12]
    for k, c in top:
        print(f"   unwrap {c:5d} {k}")
    if apply:
        return 0
    return 1 if changed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
