#!/usr/bin/env python3
"""F0 funnel (2026-12-10) — complète l'index blog statique avec tous les articles vivants.

Article vivant = client/public/blog/<slug>.html (hors index.html), non redirigé ni servi en 410 par vercel.json.
Les articles déjà liés hors des marqueurs ne sont pas répétés. Les autres sont listés, triés par titre,
dans un bloc « Mais artigos » entre <!-- f0-blog:start --> et <!-- f0-blog:end -->, avant le bloc
<!-- maillage:start --> s'il existe, sinon juste avant </main>.
Ancre = H1 existant de l'article (ou <title> sans suffixe de marque si le H1 est vide). Aucun texte rédigé.

usage: python3 scripts/f0_blog_index.py [--check]   (--check : sortie 1 si l'index changerait). Idempotent.
"""
import glob
import html
import json
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOG = os.path.join(ROOT, "client", "public", "blog")
INDEX = os.path.join(BLOG, "index.html")
START, END = "<!-- f0-blog:start -->", "<!-- f0-blog:end -->"


def text(fragment):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", fragment))).strip()


def title_of(path):
    s = open(path, encoding="utf-8").read()
    m = re.search(r"<h1\b[^>]*>(.*?)</h1>", s, re.S)
    t = text(m.group(1)) if m else ""
    if not t:
        m = re.search(r"<title>(.*?)</title>", s, re.S)
        t = re.split(r"\s+[|—–-]\s+", text(m.group(1)) if m else "")[0].strip()
    return t


def sort_key(t):
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().casefold()


def main():
    vj = json.load(open(os.path.join(ROOT, "vercel.json"), encoding="utf-8"))
    skip = {r["source"].rstrip("/") for r in vj.get("redirects", [])}
    live = {}
    for f in sorted(glob.glob(os.path.join(BLOG, "*.html"))):
        slug = os.path.basename(f)[:-5]
        url = "/blog/" + slug
        if slug == "index" or url in skip:
            continue
        live[url] = f
    old = open(INDEX, encoding="utf-8").read()
    base = re.sub(re.escape(START) + r".*?" + re.escape(END), "", old, flags=re.S)
    present = {re.sub(r"\.html$", "", h).rstrip("/") for h in re.findall(r'href="(?:https?://[^/"]+)?(/blog/[^"#?]+)"', base)}
    missing = sorted(((title_of(f), u) for u, f in live.items() if u not in present), key=lambda x: (sort_key(x[0]), x[1]))
    block = ""
    if missing:
        lis = "".join(f'<li><a href="{html.escape(u)}">{html.escape(t)}</a></li>' for t, u in missing)
        block = f'{START}<section aria-label="Mais artigos"><h2>Mais artigos</h2><ul>{lis}</ul></section>{END}'
    # Avant le bloc maillage s'il existe (inject_hub_static.py le replace juste avant </main>) : les deux
    # générateurs restent idempotents quel que soit l'ordre d'exécution.
    anchor = "<!-- maillage:start -->" if "<!-- maillage:start -->" in base else "</main>"
    assert base.count(anchor) == 1, f"index sans {anchor} unique"
    new = base.replace(anchor, block + anchor, 1)
    # F3 (2026-12-10) : le H1 « Blog — N Artigos » donne le nombre d'articles vivants (tous liés par l'index).
    new = re.sub(r"(<h1>Blog — )\d+( Artigos</h1>)", lambda m: f"{m.group(1)}{len(live)}{m.group(2)}", new, count=1)
    linked = len(present & set(live)) + len(missing)
    print(f"articles_vivants={len(live)} deja_lies={len(present & set(live))} ajoutes={len(missing)} couverts={linked}/{len(live)}")
    if "--check" in sys.argv:
        sys.exit(1 if new != old else 0)
    if new != old:
        open(INDEX, "w", encoding="utf-8").write(new)


if __name__ == "__main__":
    main()
