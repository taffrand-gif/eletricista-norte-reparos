# GATES.md — F0 funnel « débloquer l'entrée blog » — ENR
<!-- Écrit AVANT application des scripts (2026-12-09). BASE/HEAD/FILES_SHA256/POPULATION complétés après commit depuis le manifeste done-gate. -->

BASE: 30037c08b68f2dd4d3a058dcf194a663c91821c1
HEAD: <à compléter après commit>
FILES_SHA256: <à compléter>
POPULATION: <à compléter>
BRANCH: fix/funnel-f0-20261210

## Objectif mesurable (1 ligne)
ENR : index blog = 794/794 articles vivants liés ; sitemap = 100 % des articles indexables (curation noyau inchangée, décision Filipe 2026-12-09) ; 0 lien interne cassé dans le périmètre ; 0 prix/CTA/claim/texte éditorial modifié.

## Source active
- Index : `client/public/blog/index.html` — bloc `scripts/f0_blog_index.py` entre `<!-- f0-blog:start -->`/`<!-- f0-blog:end -->` (après le bloc `maillage` de `inject_hub_static.py`, non modifié).
- Sitemap servi : postbuild `scripts/curate-core-noindex.mjs` filtre sur `scripts/core-urls-enr.txt`. NON modifié.

## Gate
- CHECK index : EXPECT 794/794 articles liés depuis `/blog/`.
- CHECK sitemap : noyau blog 274 ; servi 273 ; écart 1 (`/blog/instalacao-tomadas-penedono`, absent des sitemaps sources, pas de générateur identifié) = RÉSIDU déclaré, non corrigé à la main.
- Témoin positif : `/blog/como-ligar-interruptor-duplo-simples` (noindex) présent dans l'index HEAD.
- Témoin négatif : placeholder Amazon inchangé ; zonas.html inchangé ; invariants done-gate.
- Idempotence : 2e exécution = 0 fichier modifié.

## Chaîne de preuve visée
source → généré (rejoué) → build (CNR/ENR) → HTTP local → DOM → Preview Vercel. Production : NON autorisée (merge = GO nommé Filipe).

## STOP autorisés
valeur métier manquante · lien contextuel sans cible vivante évidente · conflit de PR · changement de base · population instable · rate limit · preview inaccessible · non déterministe · périmètre dépassé

## Commande de clôture
python3 ~/agents/done-gate/done-gate.py --repo <worktree> --base <BASE> --ref fix/funnel-f0-20261210 --gates GATES.funnel-f0-20261210.md … (commande exacte consignée dans le rapport)
