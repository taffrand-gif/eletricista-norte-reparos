# Diagnostic ENR — 2026-12-25

Base worktree origin/main : 5c0f44718f1d6e1b3e937a8e7f94f240b7d9e3c5.
Branch : lot/enr-titles-money-20261225 ; PR draft autorisée, merge/Ready/Production interdits.
Registre : dernière ligne Manus ENR réservée 2026-12-25T17:01:00Z, /tmp/enr-titles-wt-20261225.
GATES écrit à 17:00:57Z avant normalizer.
Public HTTP : 28 sondes production ont échoué avec Errno 8 nodename nor servname provided, or not known ; aucun résultat production revendiqué. Échantillon conservé before/production_sample.json.
Baseline client/public AVANT : 3772 HTML, 3519 robots indexable, catégories/patterns CU a_invalid=12 (pas « sob orçamento por escrito » ni ?? ni /strong>, pas générateur CU), sans marque=813, title>65=53, meta hors 80..160=210, service mismatch=63, H1 absent/doublon=6, chevauchant.
Générateurs : client/src/App.tsx routes ; shared/cityServiceMatrix.ts + client/src/pages/CityServicePage.tsx montés ; scripts/prerender-routes-enr.mjs normalisation et catalogue ; rewrite_villes_20261217.py/data et rewrite_villages_20261217.py/data pour snapshots ; curate-core-noindex.mjs pour core + noindex postbuild (620 entrées core.txt + /blog).
Noindex légitime conservé, pas d’élargissement des indexables. Pages hors offre alarme/solaire/aquecimento noindex ou exclusion explicitée, pas rouverts.
Initial generator diagnostic : title regex `<title\b` consumed the opening quote of class attr because \b matches between e and =? Root cause corrected with tag-name lookahead `(?=[\s/>])`. All snapshot assertions compare original HEAD bytes and must preserve complete suffix after </head> exactly.
Vérif initiale normalizer deux runs 0 diff a en réalité été initialement mal interprétée : report 0/0 cache HEAD et déjà normalisé. Vérification définitive à refaire après améliorations.
Audit AVANT utilisait dernière balise title et dernière description ; l’audit final doit utiliser première title/description, conforme DOM head, pour ne pas compter les balises retirées JSX/Helmet encore présentes en source HTML.
Build initial : `npm run build` OK, log build.log ; postbuild 3773 HTML, core=620/620, noindex_new=1763 merged=1136 already=253 ; sitemaps 7044 ->1311 ; `npm test` 15/15 (node --test drift guard). Ne pas confondre build_output 3773 incluant app.html avec public 3772.
Arbitrage : seuil modification massive >20 fichiers servis = GO publication requis. PR draft uniquement, aucun publication. Corrections limitées à titles/meta et générateurs ; H1 body 6 signalés/à corriger sans drive-by.
Ne pas utiliser git checkout, ni régénération des autres dépôts. Si nécessité d’écarter artefacts dans le worktree, copie des seuls fichiers base exacts en Python, jamais checkout.

## Revalidation effective-head (2026-12-25T17:08Z)
Le parseur title `<title\b` consommait l’attribut JSX `data-loc="..."` ; défaut corrigé avec tag-name lookahead. Le premier titre est le title servi par navigateur ; les derniers titres générés par React sont des composants d’hydratation. Les normaliser tous est utile pour éviter rerenders, mais ne PAS compter les composants comme title absents/doublons d’indexation.
Dernier résidu source en première balise : no-brand 8, title>65 27, meta 1, invalid 12, service mismatch 63, H1 6. Aucun code CU malformé n’est trouvé côté ENR ; la famille bug CU ne se transpose pas mécaniquement ici.
Arbitrage nouvellement retenu : un audit source HEAD doit être réaudité avec les MÊMES parseurs que l’audit HEAD post-correctif. Les pages noindex_postbuild (253) et core hors 620 noindex ont pu biaiser le résidu et gonfler les changements metadata. Ne jamais copier les fichiers de build pour effacer cette preuve : sauvegarder l’indexation actuelle dans un index explicite et regénérer un périmètre cohérent de snapshots versionnés. Pas de mutation de robots, de core.txt, de canonicals, de sitemap.
Après build, sync-assets aligne 261 refs dans 27 HTML ; spa-entry-rename renomme index.html -> app.html et home.html -> index.html. Ces écritures sont des changements hors métadonnées et doivent être limitées aux 27 fichiers techniques déjà générés, jamais au contenu HTML de body. Le build est à rerun après les corrections finales.
