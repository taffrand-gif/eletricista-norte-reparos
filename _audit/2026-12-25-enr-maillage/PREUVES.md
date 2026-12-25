# ENR — preuves du maillage 2026-12-25

## Résultat

L’audit production fourni indiquait 30 orphelins et 41 URL unreachable sur 571 indexables. Le build de `origin/main` #849, avec baseline figée avant ce lot, avait déjà rendu 39 de ces 41 URL atteignables. Ce lot ajoute `/eletricista-barqueiros` et `/eletricista-queiriz` : **2 URL nouvelles atteignables**, les deux à 1 clic.

La population locale stabilisée compte 572 URL (571 de l’audit + `/blog`, explicitement ajouté). Avant : 2 orphelins et 2 unreachable ; après : **0 orphelin et 0 unreachable**. Les 42 URL du GATES (41 unreachable + `/blog`) sont toutes à profondeur ≤3, dont 42/42 sources HTML existantes.

Le bloc `Guias e artigos do blog` contient **28 hrefs distincts** : `/blog`, 25 articles, 2 pages racine. Il ajoute **27 hrefs nouvelles dans l’accueil**, `/blog` ayant déjà des liens entrants dans le footer home de main. Le footer React est synchronisé avec le footer de l’accueil statique. Les articles non directement listés sont atteignables par l’index blog existant, en 2 clics.

## Commandes et sorties

```text
BASE=81764720502954bbfb790ca4b76268a790310503
WORKTREE=/tmp/enr-maillage-wt-20261225
BRANCH=lot/enr-maillage-20261225

npm run build
BUILD_AFTER_EXIT=0
check-sitemap OK
✓ postbuild prerender assets: 215 refs réalignées dans 23 HTML
[curate-core-noindex] html=3769 core=620/620 noindex_new=1759 noindex_merged=1136 noindex_already=253 skipped=1 missing_head=0
[curate-core-noindex] sitemaps: 7044 URLs -> 1311 conservees
[dedupe-canonicals] pages=0 remplacees=0 inserees=0 deja_ok=0 absentes=0
```

```text
python3 _audit/2026-12-25-enr-maillage/check_maillage_local.py
BASELINE_DEEP=2 BASELINE_ORPHANS=2
AFTER_DEEP=0 AFTER_ORPHANS=0
NEWLY_REACHABLE=[
 ('https://eletricista-norte-reparos.pt/eletricista-barqueiros', 'unreachable', 1),
 ('https://eletricista-norte-reparos.pt/eletricista-queiriz', 'unreachable', 1)
]
GATE_LOCAL_EXIT=0
BFS_FINAL_EXIT=0
```

```text
EXISTING_FILES=42/42 ; FOOTER_BLOCK_HREFS=28 ; NEW_HOME_HREFS=27
footer_static_parity=true
existing_blog_index_missing_targets=[]
existing_source_files_missing=[]
bad_depths={}
```

```text
git diff --check
exit 0, aucune sortie
```

Les liens ajoutés dans le HTML utilisent des chemins propres sans extension, cohérents avec le footer existant. Aucun fichier `title`, description, breadcrumb, sitemap, robots ou whitelist n’est modifié. Le diff servi de `client/public/home.html` est limité au footer : le préfixe jusqu’à `<body` est inchangé.

## Témoins préexistants

```text
python3 /tmp/enr-f0-head.py --check   # script HEAD, ROOT pointant vers ce worktree
articles_vivants=739 deja_lies=268 ajoutes=471 couverts=739/739
exit 1
```

Ce résultat est préexistant à ce lot : `f0_blog_index.py` attend encore 471 articles déjà complétés par `inject_hub_static.py`. Aucun des deux générateurs ni `blog/index.html` n’est modifié.

## NON VÉRIFIÉ

- Recrawl production après merge : 30 orphelins / 41 unreachable ne sont pas re-mesurés.
- Preview Vercel, DOM, consentement, IndexNow/GSC.
- Gate indépendant et passage Ready.
- Le calcul BFS est local sur `dist/public`, pas une preuve HTTP/DOM production.

La simulation utilise la liste des 571 URL indexables de l’audit et l’index `/blog` absent de sa sitemap. `baseline_home_links.json` conserve les hrefs de l’accueil d’origin/main avant ce lot ; `local_bfs_after.json` contient toutes les profondeurs après lot.

Merge = GO Filipe. Aucun push main, aucun merge.
