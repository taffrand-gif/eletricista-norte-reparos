# GATES — ENR FAQPage JSON-LD, 2026-12-25

BASE: 74ee96ed15055d44659a6c0bf3f0c995972ff783
HEAD: commit unique à produire sur lot/enr-faqpage-20261225.
FILES_SHA256: voir files.sha256, chemins triés ; 30 snapshots + script/test/audit, coordination hors dépôt.
POPULATION: 620 routes `scripts/core-urls-enr.txt`, invariants check-sitemap.
BRANCH: lot/enr-faqpage-20261225

## Objectif mesurable

Ajouter une FAQPage JSON-LD valide et une FAQ visible avec 4–6 paires Q/R strictement identiques sur chacune des 30 pages ENR indexables signalées sans FAQPage le 2026-12-25, sans modifier leurs autres éléments.

## Source active

Snapshots persistants `client/public/*.html` extraits par `git archive HEAD`, générateur idempotent `scripts/enr_faqpage_jsonld_20261225.py` (--check/--apply), manifeste `_audit/2026-12-25-enr-faqpage/indexable-urls.txt`, données éditoriales explicites par route dans le script. Modèle technique : `scripts/enr_breadcrumb_jsonld_20261225.py`. Source métier en lecture seule : `~/work/Sites/_governance/20-BUSINESS-FACTS.json`. La campagne normalizer antérieure et les templates React ne sont pas des sources actives de ce lot.

## Gate

- Motif exact : un bloc `script type="application/ld+json"` FAQPage et une section visible `data-enr-faq="20261225"`, par HTML dans le périmètre de l’audit.
- Attendu : 30/30 pages corrigées ; 0 résiduel `--check` ; 180 Q/R (6 par page) ; 6 pour les quatre pages d’index, 4 pour `seguro-responsabilidade-civil-eletricista` si la matière éditoriale ne soutient pas une cinquième question distincte ; 6 paires sur 29 pages, 4 sur seguro-responsabilidade-civil-eletricista ; total 178.
- Réponses : 40–80 mots par réponse, texte visible identique au `acceptedAnswer.text`, question identique à `name` et au `summary`.
- Témoins positifs : une page documentaire, une page ville, une page district, une page index et une page service ; 30 pages toutes contrôlées ; 540/571 FAQPage existantes non touchées.
- Témoin négatif légitime : une page ENR hors liste avec FAQPage, un snapshot noindex et une page exclue, strictement inchangés.
- Invariants protégés : title, meta, canonical, robots, breadcrumb existant, contenu hors bloc FAQ, liens, CTA, tracking, prix, maillage. Seul ajout autorisé : un bloc JSON-LD immédiatement avant `</head>` et une section visible immédiatement avant `</main>` ou à défaut `</footer>` du contenu, plus le script/manifeste/audit.
- Interdits contrôlés sur les textes ajoutés uniquement : garantiz, resposta rápida, O ÚNICO, Preços Fixos, avis, comparatifs, noms de concurrents, emojis et marqueurs PT-BR ; réponse déclarative, pas de nouveaux prix, zones, délais, capacités ou équipements.
- Build : `npm run build` ; `npm run postbuild` ; `node scripts/check-sitemap.mjs` ; core 620/620 HTML servis ; 612 FAQPage core dont 8 absents hors scope, non touchés ; sitemap inchangé.
- Idempotence : deux exécutions `--apply` consécutives, seconde 0 changement ; `--check` exit 0 après commit ; régénération sur base isolée identique au HEAD.

## Chaîne de preuve visée

source persistante → JSON-LD + FAQ visible → build → contrôle HTML/JSON → PR draft. HTTP Preview/DOM/Production NON VÉRIFIÉS : pas de déploiement requis par ce lot. Contrôle indépendant non revendiqué.

## STOP autorisés

Source métier insuffisante ou ambiguë ; conflit de PR ; base changée ; population instable ; blocage réseau/API ; résultat non déterministe ; périmètre dépassé.

## Commande de clôture

`python3 scripts/enr_faqpage_jsonld_20261225.py --check --audit-json=/Users/admin/norte-concurrents-2026-12-25/faqpage_gaps_20261225.json` ; `npm run build` ; `npm run postbuild` ; `node scripts/check-sitemap.mjs` ; `git diff --check` ; hook pre-commit normal sans --no-verify ; commit unique ; push branche ; `gh pr create --draft --repo taffrand-gif/eletricista-norte-reparos --base main --head lot/enr-faqpage-20261225`.

Aucun merge, aucun push sur main, aucune exception signée ou auto-autorisée.

## Validation avant commit

30/30 cibles, 178 paires, 0 résiduel ; 6 tests OK ; min50/max80 mots ; 0 marqueur PT-BR/proscrit ; JSON/HTML identiques ; diff source strictement les 2 ajouts sur 30 pages ; non-target/noindex/sitemap inchangés ; build/postbuild/check-sitemap OK ; second apply changed0/written0 ; diff source SHA256 `7d89ac9bb74d03013e39f8df3360928f7b2ae109ac6822974c7381958789093f`.
