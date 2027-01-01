# GATES.md — Resserrement baseline ENR

BASE: 32650358c1
HEAD: ce commit
BRANCH: ci/enr-baseline-tight-20270101
POPULATION: client/public/**/*.html (3767 HTML servis)
done-gate : non applicable (4 fichiers statiques, 1 ligne/fichier)

## Objectif mesurable
Baseline `check_static` ENR : 4 → 0 entrées (les 4 corrigées), sans autre modification.

## Source active (cause racine)
- `melhor-avaria-vila-real.html` (« > » après `</style>`) et `domotica-casa-inteligente.html` (description orpheline avant `twitter:image`) : introduits par #214 `prerender-guias-enr.mjs` (e4eda139d8, 2026-07-19). Version actuelle du gabarit (l.126-207) PROPRE → pas de réintroduction.
- `eletricista-abacas.html` (ancienne description orpheline après viewport) : script one-shot d'audit (ec2625ed90 2026-12-01) ; meta description actuelle présente.
- `aquecimento-eletrico-macedo.html` : `<head>` jamais fermé (sticky-cta/h1/DGEG/JSON-LD/bannière RGPD tous dans <head>), `</body></html>` final orphelin. Aucun script versionné ne génère ce bloc.
- Garde : `check_static` CI avec baseline (ratchet) — après ce lot, baseline vide : toute récidive = CI rouge.

## Motifs exacts (script scripts/fix_baseline_enr_20270101.py, idempotent --check/--apply)
- F1 melhor : `</style>\n> <meta name="twitter:card"` → `</style>\n<meta name="twitter:card"` (chevron résiduel)
- F2 domotica : ligne texte orpheline entre `twitter:title` et `twitter:image` → supprimée (description vivante déjà dans meta description + JSON-LD)
- F3 abacas : ligne texte orpheline (ancienne description avec tarifs) entre viewport et `og:` → supprimée (meta description vivante présente)
- F4 aquecimento : `</style><div class="sticky-cta">` → `</style></head>\n<body><div class="sticky-cta">`

## Témoins
- Positif : title/description/canonical/JSON-LD/tel/WhatsApp inchangés (diff = 1 ligne/fichier sauf aquecimento 1→2).
- Négatif : 3763 autres HTML intacts ; quality-gate ENR inchangé (18 tsc / 181 eslint).

## Gate
1. fix --check avant : 4 ; --apply ; re --check : 0
2. `ci:static --baseline` : 0 problème ; `--write-baseline` → 0 entrée
3. selftest 16/16 ; `ci:quality` PASS ; build OK ; CI PR verte
4. git diff --numstat : 4 fichiers client/public uniquement

## STOP
invariant modifié · base changée · conflit PR · valeur métier douteuse

## Clôture
FINI = [commande][population][commit][source][niveau][production][exceptions]
