# GATES.md — ENR BreadcrumbList JSON-LD indexable

BASE: 393a157c54beedc356e21bfe0e8c80f3b63650d0
HEAD: pending-commit — sha final dans le retour et commentaire de PR
FILES_SHA256: 2825f34ebbe7122e698e342fcd53d7a77597575bd192a0c08c68da6e8a8bbb70
POPULATION: audit ENR_pages 571 indexables ; 570 mappées source ; 191 cibles ; 1 EXCLUDED ; racine générée au build
BRANCH: lot/enr-breadcrumb-jsonld-20261225

## Objectif mesurable

Ajouter un BreadcrumbList valide aux191 pages de l’audit indexable sans balisage, hors EXCLUDED, sans modifier l’indexabilité ni les générateurs.

## Source active

Snapshots `client/public/**/*.html` lus via `git archive HEAD client/public`, comme le générateur titres du25/12 (`scripts/enr_money_titles_20261225.py:123-143`). Nouveau script `scripts/enr_breadcrumb_jsonld_20261225.py`. `scripts/core-urls-enr.txt` est seulement lu et contraint le manifeste ; il n’est pas modifié.

Ce document a été écrit le25/12 à17:54Z, avant le code et les snapshots. Il est complété ci-dessous avec les résultats observés, sans changer les critères initiaux.

Le manifeste `indexable-urls.txt` contient les571 URL de l’audit `ENR_pages` à `noindex=false`. L’audit est : `/Users/admin/norte-concurrents-2026-12-25/audit_4sites_20261225.json`. Le script contrôle l’inclusion de ces URL dans le noyau. Les autres pages source du noyau ne sont pas élargies ou modifiées. Le build de la whitelist actuelle observe619 indexables ; seules les570 URL auditées mappées sur source et leurs191 insertions constituent le périmètre de ce lot. La page racine est prérendue au build et absente de `client/public/index.html` ; ses BreadcrumbList restent intacts.

## CHECK / EXPECT

| CHECK | EXPECT initial | Résultat |
|---|---|---|
| Audit | 571 indexables, 379 balisés, 192 manquants | PASS_SOURCE : 571 / 379 / 192, JSON source inchangé |
| Périmètre | 191 injections, 1 cible EXCLUDED, racine non injectée | 570 mappées =378 balisées +191 injectées +1 EXCLUDED |
| JSON-LD injecté | 100 % parse JSON, BreadcrumbList, positions1..n, dernier item URL réelle | 191/191 valides |
| Noms | H1 existant, fallback title sans ` | Norte Reparos` ; PT-PT/accents conservés | PASS_SOURCE |
| Fil d’Ariane | Início ; Blog `/blog/` sur `/blog/<page>` ; aucun parent inventé | PASS_SOURCE, ville 2 items, article blog3 items |
| Head-only | Un script marqué `data-enr-breadcrumb-jsonld="20261225"` avant `</head>` | PASS_SOURCE ; 191 fichiers, 191 blocs uniques |
| Invariants | Hors bloc injecté = archive HEAD octet pour octet ; zéro lien ajouté | PASS_SOURCE, toutes les pages comparées |
| Robots/canonical/sitemap | Aucun changement | PASS_SOURCE, whitelist et curation inchangées |
| Noindex/EXCLUDED | Tous intouchés | 253 noindex +13 EXCLUDED, intersection0 |
| Diff | Seulement191 snapshots + outils/preuves | Diff source exactement191 ; `git diff --check` exit0 |
| Build | Exit0, curation sans erreur, JSON-LD conservé | PASS_BUILD local : core620/620, missing_head0,191 scripts conservés |
| Population build du manifeste | 570 indexables :569 balisées +1 EXCLUDED | PASS_BUILD ;24 autres manquants hors audit source, non modifiés et listés dans report.json |
| Idempotence | Après commit, relance changed0, written0, check exit0 | À exécuter après le commit unique |
| Audit après | 379 →570 ; 192 →1 EXCLUDED | Projection déterministe, production non vérifiée |
| Git | Un commit, hook sans `--no-verify`, PR draft, aucun merge | À exécuter après validation |

## Témoins

Positif ville : `client/public/eletricista-braganca.html`, Início → H1 existant, dernier item `/eletricista-braganca`.
Positif sous-dossier : `client/public/blog/aumento-potencia-e-redes.html`, Início → Blog → H1.
Positif existant : `client/public/5-sinais-instalacao-eletrica-perigosa.html`, ignoré, intact.
Négatif cible : `client/public/aquecimento-eletrico-mogadouro.html`, EXCLUDED intact.
Négatifs : toutes les pages source noindex, toutes les pages hors manifeste source, tous les contenus hors bloc injecté.

## Invariants protégés et exception

Interdits : modification whitelist, `curate-core-noindex`, robots, canonical, sitemap, générateurs, body/H1/title/meta, liens, prix, numéro, WhatsApp, GA4/RGPD. Aucune exception de gate ni auto-autorisation. L’unique exception fonctionnelle attendue est `aquecimento-eletrico-mogadouro`, EXCLUDED demandé par le lot, qui empêche le zéro absolu des571. Les24 autres manquants du build sont hors périmètre de l’audit, pas des cibles manquées.

## Commande de clôture

```bash
python3 scripts/enr_breadcrumb_jsonld_20261225.py --check \
  --audit-json=/Users/admin/norte-concurrents-2026-12-25/audit_4sites_20261225.json
# Précommit :191 diff HEAD attendus, exit1. Postcommit :0 diff, exit0.
npm run build
git diff --check
```

Preuves : `report.json`, `build-evidence.txt` (copie du journal généré, les fichiers .log étant ignorés par Git), `RAPPORT.md`, manifeste `indexable-urls.txt`. Chaîne atteinte localement : SOURCE + BUILD. NON VÉRIFIÉ : HTTP, DOM, Preview, Production et done-gate complet. **merge = GO Filipe**, aucun merge effectué.

Le commit unique est créé après les preuves et relances. Les champs HEAD/SHA256 sont un manifeste de clôture laissé au parent : le HEAD d’un commit ne peut pas être inscrit dans son propre contenu sans un second commit. Aucun commit de preuve séparé ne sera créé.
