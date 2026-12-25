# ENR — BreadcrumbList JSON-LD, 2026-12-25

191 pages ont reçu un BreadcrumbList valide. L'audit de référence contient 571 pages indexables : 379 avec BreadcrumbList avant le lot, 570 après projection. La cible restante `aquecimento-eletrico-mogadouro` est volontairement EXCLUDED.

## Périmètre et source

Branche : `lot/enr-breadcrumb-jsonld-20261225` ; base `393a157c54beedc356e21bfe0e8c80f3b63650d0` ; worktree `/tmp/enr-bc-wt-20261225`. Source de comparaison : `git archive HEAD client/public`, comme dans `enr_money_titles_20261225.py`. Aucune whitelist, aucun robots, canonical, sitemap, générateur ou contenu body n'est modifié.

Le fichier `indexable-urls.txt` conserve les 571 URL de l'audit `ENR_pages` à `noindex=false`. Le script utilise ce manifeste et contrôle qu'il reste inclus dans `scripts/core-urls-enr.txt`. Il évite ainsi de traiter des pages du noyau source absentes de cet audit : le build local observe 619 indexables avec la whitelist actuelle inchangée. Ces autres pages restent intactes ; aucun élargissement du périmètre n'est revendiqué.

La page racine est prérendue au build et absente de `client/public/index.html`. Elle conserve ses BreadcrumbList existants. Les 570 autres URL de l'audit sont mappées sur des snapshots. Parmi elles : 378 ont déjà le balisage, 191 sont injectées, 1 est EXCLUDED.

## Contrôles

| Contrôle | Résultat mesuré |
|---|---|
| Insertions | 191 fichiers ; 191 scripts injectés |
| JSON-LD injectés | 100 % JSON valides ; schéma BreadcrumbList et positions 1..n vérifiés |
| Noms | H1 existant ou fallback title ; accents conservés, aucune ville ajoutée |
| Parent | Início pour toutes les pages ; Blog `/blog/` uniquement sur `/blog/<page>` |
| Dernier item | URL réelle du chemin du snapshot |
| Invariants | Recomposition depuis archive HEAD = snapshot actuel hors bloc injecté ; zéro autre modification |
| `git diff --check` | Exit 0 |
| Diff source | Exactement les 191 fichiers listés dans `report.json`, aucun diff hors liste |
| `npm run build` | Exit 0 ; `[curate-core-noindex] html=3769 core=620/620 ... missing_head=0` |
| Persistance dist | 191 scripts injectés conservés ; périmètre audité : 569 indexables avec balisage + 1 EXCLUDED |
| Audit avant/après | 379 → 570 BreadcrumbList ; 192 → 1 manquant EXCLUDED |
| Pages source noindex | 253, intouchées |
| Pages source EXCLUDED | 13, intouchées ; intersection des deux ensembles : 0 |
| Cible EXCLUDED | 1 (`aquecimento-eletrico-mogadouro`) |

Le build conserve la politique existante et observe 619 indexables hors périmètre du manifeste de571. Aucun de ces autres snapshots n'est modifié. Les24 manquants supplémentaires du build ne sont pas des cibles de ce lot ; ils sont explicitement listés dans `report.json → build.missing`.

## Commandes de preuve

```bash
python3 scripts/enr_breadcrumb_jsonld_20261225.py --check \
  --audit-json=/Users/admin/norte-concurrents-2026-12-25/audit_4sites_20261225.json
# Avant commit : exit 1 car les 191 insertions sont encore des modifications HEAD.
# Après commit : exit 0, changed=0, written=0, rapport stable.

npm run build
# Journal local ignoré par Git : build.log
# Copie versionnée : build-evidence.txt

git diff --check
git diff -U0 -- client/public/eletricista-braganca.html \
  client/public/blog/aumento-potencia-e-redes.html
```

## Preuve et intégration

`PASS_SOURCE + PASS_BUILD` sur la population auditée et les191 insertions. NON VÉRIFIÉ : HTTP public, DOM rendu, Preview, Production, done-gate complet. Aucun merge, aucun push sur main et aucun déploiement. La PR est créée en draft uniquement. **merge = GO Filipe**.

L'audit source n'est pas modifié. Les projections et la liste des cibles/EXCLUDED sont dans `report.json` ; le périmètre exact est dans `indexable-urls.txt`. L'unique exception fonctionnelle n'est pas une exception de gate : elle résulte de l'exclusion EXCLUDED demandée pour le lot.

Commit unique et URL de PR seront renseignés dans le retour au parent après création. Les champs HEAD/SHA256 de GATES conservent leur statut de manifeste de clôture, sans ajouter de commit de preuve séparé.
