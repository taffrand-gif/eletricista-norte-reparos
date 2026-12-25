# GATES.md — ENR titles money / villes — 2026-12-25

BASE: 5c0f44718f8f9d92b8fd262488ebc7b06547e647
HEAD: PENDING — remplir après le commit
FILES_SHA256: PENDING — liste triée base..HEAD + SHA-256 final
POPULATION: 3772 snapshots HTML `client/public` + 135 routes React générées (68 service×ville + 34 cities concelhos + 1 home + 1 ServiceHub /instalacao-eletrica + 26 routes catalogue prérendu + 4 guides + 1 SPA app) ; `dist/public` aussi scanné au build ; sitemap XML/IndexNow en lecture
BRANCH: lot/enr-titles-money-20261225

## Objectif mesurable (1 ligne)

Ramener à zéro les six catégories SEO sur les pages indexables de la population servie, au niveau des générateurs React/statiques et de leurs snapshots, sans toucher aux services, prix, zones, numéros, robots, canonicals, JSON-LD ou tunnel.

## Source active (preuve chemin:ligne — sinon « À REVOIR — SOURCE ACTIVE NON PROUVÉE »)
- Routes : `client/src/App.tsx:127-219` (ville, hubs, SPA), `client/src/App.tsx:212-217` (service×ville/freguesias).
- Service×ville : `shared/cityServiceMatrix.ts:20-64` + `shared/serviceConfig.ts:158-305`, monté `client/src/pages/CityServicePage.tsx:19-38` ; H1 `:79-81`.
- Hubs : `scripts/prerender-routes-enr.mjs:181-252` + routes ServiceHub dans App.tsx ; générateur DOM Playwright : `scripts/prerender-routes-enr.mjs:362-628`.
- Normalisation snapshot : `scripts/prerender-routes-enr.mjs:54-98` (coupe titre sans marque, desc >165 au lieu de >160, fallback sans téléphone).
- Villes statiques persistantes : `scripts/rewrite_villes_20261217.py:147-162`, données `scripts/villes_data_20261217.json` ; villages `scripts/rewrite_villages_20261217.py:147-162`.
- Blog et statique : snapshots sous `client/public/**.html`, data `client/src/data/blogArticles.ts` quand la balise y vit ; normalisation générique par `scripts/enr_money_titles_20261225.py`.
- Build/indexation : `package.json:9-13`, `scripts/curate-core-noindex.mjs:28-49,81-127` (core base = 620 entrées + `/blog`, ne PAS élargir).

## Gate
- Motif exact : `<title>` vide/doublon/corrompu ou >65 ; absence de `Norte Reparos` sur robots indexable ; description absente/<80/>160 ; service déclaré incompatible avec le titre ; H1 absent/doublon.
- Attendu (résiduel) : catégories a–f = 0 sur population indexable ; hors périmètre = pages `noindex` conservées, contenu hors offre existant ne pas rouvrir, `/admin/track` sans indexation explicite ne pas publier.
- Témoins positifs : villes cœur indexables, service×ville réellement généré, village, blog, sous-dossier, hubs prérendus, source React, snapshot idempotent ; audit AVANT 813 sans marque / 210 meta hors bornes / 53 titres longs / 12 titres invalides / 63 mismatch / 6 H1 (chevauchants).
- Témoin négatif légitime : `/avaria-eletrica-braganca` (déjà noindex, hors noyau), `/aquecimento-eletrico-*` (hors offre, noindex), toutes les autres pages `noindex` et l'administration ; ne pas transformer robots/canonicals/sitemap pour les rouvrir.
- Invariants protégés : texte principal, H1 existant, canonical, robots, JSON-LD, prix et mentions DGEG, tel/WhatsApp/CTA, GA4/Consent Mode/RGPD, liens, séparation métiers ; modification autorisée strictement title/og:title/twitter:title + description/og:description/twitter:description sur catégories a–f. Réparation locale d'une erreur H1 de ville témoin seulement si preuve ; autres H1 signalés.
- Régénération : `node scripts/prerender-routes-enr.mjs --sync-assets` (pas Playwright) pour réaligner bundles ; `python3 scripts/enr_money_titles_20261225.py --check` ; rejouer générateur ×2 = 0 diff ; `npm run build` ; `npm test` ; audit après ; garde diff restreint. Si Playwright indisponible, DOM/browser NON VÉRIFIÉ, aucune prétention PREVIEW.

## Chaîne de preuve visée
source → généré → build → HTTP → DOM → production
SOURCE/BUILD local visés ; HTTP public indisponible (résolution DNS sandbox échouée sur 28 sondes), PREVIEW/Production NON VÉRIFIÉ et NON publiés ; aucun formulaire ou CTA exécuté.

## STOP autorisés (/loop continue sinon)
valeur métier manquante · conflit de PR · changement de base · population instable · rate limit · preview inaccessible · résultat non déterministe · périmètre dépassé

## Arbitrage et retour arrière
Arbitrage : corrigés aux générateurs source et snapshots régénérés sans générer de nouveaux fichiers servis ; toutes les balises existantes gardent leur service et leur ville. Les SEO de 813 pages sans marque n'ajoutent que la marque/format demandé, sans assertion métier nouvelle. Aucune preuve que la génération massive de ces 813 pages est autorisée : lot préparatoire = PR draft seulement ; toute publication nécessite GO nommé séparé (plus de 20 fichiers servis, doctrine §4 bis). Pas de merge, Ready, push main, force-push, GBP, adresses par ville.
Retour arrière : `git revert <commit_final>` dans le worktree/PR ; `git checkout -- <fichiers hors périmètre>` uniquement pour écarter les artefacts locaux non versionnés (worktree isolé, aucun checkout du dépôt principal).

## Commande de clôture
`python3 ~/agents/done-gate/done-gate.py --help` ; adapter avec `--repo /tmp/enr-titles-wt-20261225 --base 5c0f44718f8f9d92b8fd262488ebc7b06547e647 --ref HEAD --gates _audit/2026-12-25-enr-titles-money/GATES.md` seulement si compatible avec le protocole local ; sinon consigner les limites de contrôle et fournir audit + build + tests reproductibles. Le done-gate ne déclenche jamais de merge.
