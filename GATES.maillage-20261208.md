# GATES — ENR maillage + mots-clés (2026-12-08)

BASE: 09312c721e
HEAD: 39c161524b (commit de code du lot ; ce commit GATES suit)
BRANCH: feat/maillage-enr-20261208
Mesures : `_audit/2026-12-08-maillage-mots-cles/` (crawl.py DOM Playwright + routage vercel.json émulé ; analyze.py)

## Objectif mesurable
URLs de sitemap.xml (seul sitemap déclaré : robots.txt + GSC ; sitemap-plain/extra = 301 vers lui) orphelines (DOM, depuis /) : 272/701 → 0.
Pages d'argent à profondeur > 3 : 38 → 0. Accueil déclaré dans sitemap.xml (absent avant).

## Source active
- /zonas : `client/src/pages/Zonas.tsx` (React, prérendu en `client/public/zonas.html` par `scripts/prerender-routes-enr.mjs` au postbuild) + nouveau composant `client/src/components/HubMaillage.tsx` qui lit `client/src/data/hub-maillage.json` (gen_hub.py, depuis dist/public/sitemap.xml) : arbre district → concelho + groupes hors blog.
- /blog/ : fichier statique `client/public/blog/index.html` ; bloc « Mais artigos » entre marqueurs écrit par `scripts/inject_hub_static.py` (articles du sitemap absents de l'index).
- sitemap : `client/public/sitemap.xml` (+ accueil), filtré au postbuild par `scripts/curate-core-noindex.mjs`.

## Gate
- CHECK-1 : `python3 scripts/inject_hub_static.py --check` → EXPECT `change=0`.
- CHECK-2 : `npm run build` → EXPECT exit 0 (check-sitemap inclus).
- CHECK-3 crawl : EXPECT `sitemap_orphelines = 0`, `money_profondeur_gt3 = 0`, `sitemap_non_200 = 0`, `/` présent dans dist/public/sitemap.xml.
- CHECK-4 : 0 lien du hub vers une URL non-200 ; pages blog à trafic GSC (top 20) : title/H1/canonical inchangés.
- Témoin négatif : title, H1, meta, canonical, robots, JSON-LD, tel, WhatsApp, GA4/Consent inchangés hors /zonas et /blog/.
- Invariants : aucun prix, délai ou zone ajouté ; sitemaps non déclarés non modifiés (lot séparé).

## Chaîne de preuve visée
source → build → DOM local (crawl) → Preview Vercel → production : NON (GO nommé Filipe).

## STOP
valeur métier manquante · 301 · conflit de PR · changement de base · périmètre dépassé.
