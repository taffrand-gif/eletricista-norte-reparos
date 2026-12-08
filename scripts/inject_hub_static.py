#!/usr/bin/env python3
"""Écrit la carte de maillage dans les pages statiques servies (HTML lu sans JavaScript).

usage: python3 scripts/inject_hub_static.py [--check]
Source : client/src/data/hub-maillage.json (~/agents/maillage/gen_hub.py, depuis dist/public/sitemap.xml).
- client/public/zonas.html : arbre district -> concelho + groupes hors blog (même contenu que le composant
  React HubMaillage, rendu à l'hydratation). La snapshot n'est PAS re-prérendue : le prérendu actuel
  diverge des snapshots commitées (texte, JSON-LD), on n'y touche qu'entre les marqueurs.
- client/public/blog/index.html : articles du sitemap absents de l'index (« Mais artigos »).
Blocs entre <!-- maillage:start --> et <!-- maillage:end -->, avant </main>. Idempotent. --check : sortie 1 si changement.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "client" / "public"
HUB = json.loads((ROOT / "client" / "src" / "data" / "hub-maillage.json").read_text(encoding="utf-8"))
START, END = "<!-- maillage:start -->", "<!-- maillage:end -->"
BLOG = "Artigos do blog"


def strip(s):
    return re.sub(re.escape(START) + r".*?" + re.escape(END), "", s, flags=re.S)


def ul(links):
    return "<ul>" + "".join(f'<li><a href="{html.escape(l["href"])}">{html.escape(l["text"])}</a></li>' for l in links) + "</ul>"


def place(base, block):
    assert base.count("</main>") == 1
    return base.replace("</main>", (START + block + END if block else "") + "</main>", 1)


out = {}
# /zonas
p = PUB / "zonas.html"
old = p.read_text(encoding="utf-8")
parts = ['<section aria-label="Todas as páginas por concelho e serviço"><h2>Serviços por distrito e concelho</h2>']
for d in HUB["districts"]:
    parts.append(f"<h3>Distrito de {html.escape(d['name'])}</h3>")
    for c in d["concelhos"]:
        parts.append(f"<h4>{html.escape(c['name'])}</h4>{ul(c['links'])}")
for g in HUB["groups"]:
    if g["title"] != BLOG:
        parts.append(f"<h3>{html.escape(g['title'])}</h3>{ul(g['links'])}")
parts.append("</section>")
out[p] = (old, place(strip(old), "".join(parts)))
# /blog/
p = PUB / "blog" / "index.html"
old = p.read_text(encoding="utf-8")
base = strip(old)
present = {re.sub(r"\.html$", "", h).rstrip("/") for h in re.findall(r'href="(/blog/[^"#?]+)"', base)}
posts = next(g["links"] for g in HUB["groups"] if g["title"] == BLOG)
missing = [l for l in posts if l["href"].rstrip("/") not in present and l["href"].rstrip("/") != "/blog"]
block = f'<section aria-label="Mais artigos"><h2>Mais artigos</h2>{ul(missing)}</section>' if missing else ""
out[p] = (old, place(base, block))

dirty = [p for p, (a, b) in out.items() if a != b]
if "--check" in sys.argv:
    print(f"CHECK fichiers_a_changer={len(dirty)} articles_manquants={len(missing)}")
    sys.exit(1 if dirty else 0)
for p in dirty:
    p.write_text(out[p][1], encoding="utf-8")
print(f"WROTE {len(dirty)} fichiers ; articles_ajoutes={len(missing)}")
