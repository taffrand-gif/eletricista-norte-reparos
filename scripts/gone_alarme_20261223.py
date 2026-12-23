#!/usr/bin/env python3
"""ENR: serve 410 for the 82 alarm pages (Filipe, 2026-12-23: no alarm work).

Idempotent. Run from the repository root: python3 scripts/gone_alarme_20261223.py .
- deletes client/public/alarme-*.html and client/public/blog/*alarme*.html
- adds a 410 redirect for each path, with and without .html
- removes the /alarme-:city rewrite and the X-Robots-Tag headers of these paths
- removes the URLs from the source sitemaps and the IndexNow list
- records the deleted files in DELETE-MANIFEST.json
"""
import json, os, re, sys

root = sys.argv[1] if len(sys.argv) > 1 else "."
os.chdir(root)
PUB = "client/public/"
NOTE = ("2026-12-23 GO Filipe (« pages alarme en 410 ») : Norte Reparos ne fait pas "
        "d'alarme ; 82 pages alarme supprimées (410).")

# list taken from the base tree (57c5a2413d) by matching
# ^client/public/(alarme-[a-z-]+|blog/[a-z-]*alarme[a-z-]*)\.html$
files = open("scripts/gone_alarme_20261223.txt").read().split()
man = json.load(open("DELETE-MANIFEST.json"))
assert len(files) == 82, len(files)
paths = ["/" + f[len(PUB):-5] for f in files]
pset = set(paths)

for f in files:
    if os.path.exists(f):
        os.remove(f)

# vercel.json, edited as text to keep the existing formatting
vj = open("vercel.json").read()
cfg = json.loads(vj)
have = {r["source"] for r in cfg["redirects"] if r.get("statusCode") == 410}
new = [s for p in paths for s in (p, p + ".html") if s not in have]
if new:
    lines = "".join('    {"source": "%s", "statusCode": 410, "destination": "/"},\n' % s for s in new)
    vj = vj.replace('"redirects": [\n', '"redirects": [\n' + lines, 1)
vj = re.sub(r'\n    \{\n      "source": "/alarme-:city",\n      "destination": "/alarme-:city\.html"\n    \},', "", vj)
def drop_header(m):
    return "" if m.group(1) in pset else m.group(0)
vj = re.sub(r'\n    \{\n      "source": "([^"]+)",\n      "headers": \[\n(?:(?!\n    \}).)*\n    \},', drop_header, vj, flags=re.S)
cfg = json.loads(vj)
assert not any(r.get("source") == "/alarme-:city" for r in cfg["rewrites"])
assert not any(h["source"] in pset for h in cfg["headers"])
open("vercel.json", "w").write(vj)

# sitemaps and IndexNow
def is_gone(url):
    p = re.sub(r"^https://eletricista-norte-reparos\.pt", "", url)
    return re.sub(r"\.html$", "", p) in pset
for f in sorted(os.listdir(PUB)):
    if re.match(r"sitemap.*\.xml$", f):
        fp = PUB + f
        s = open(fp).read()
        t = re.sub(r"\s*<url>\s*<loc>([^<]+)</loc>(?:(?!</url>).)*</url>",
                   lambda m: "" if is_gone(m.group(1)) else m.group(0), s, flags=re.S)
        if t != s:
            open(fp, "w").write(t)
ix = PUB + "eletricista-norte-reparos-indexnow-urls.txt"
lines = open(ix).read().split("\n")
open(ix, "w").write("\n".join(l for l in lines if not is_gone(l.strip())))

# DELETE-MANIFEST.json
for f in files:
    if f not in man["paths"]:
        man["paths"].append(f)
man["sitemap_only_paths"] = [p for p in man["sitemap_only_paths"] if p not in files]
if NOTE not in man["reason"]:
    man["reason"] += " | " + NOTE
open("DELETE-MANIFEST.json", "w").write(json.dumps(man, ensure_ascii=False, indent=2) + "\n")
print(f"gone={len(files)} redirects_added={len(new)}")
