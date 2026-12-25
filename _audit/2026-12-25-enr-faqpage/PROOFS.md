# Preuves — ENR FAQPage 2026-12-25

BASE: 74ee96ed15055d44659a6c0bf3f0c995972ff783
BRANCH: lot/enr-faqpage-20261225
COMMIT: sera renseigné dans la PR après création

## Population et rédaction

`python3 scripts/enr_faqpage_jsonld_20261225.py --apply --audit-json=/Users/admin/norte-concurrents-2026-12-25/faqpage_gaps_20261225.json`
```
{"target_count": 30, "qa_pairs": 178, "source_missing_before": 30, "targets_valid_after": 30, "residual_in_scope_after": 0, "changed": 0, "written": 0}
```

Second apply immédiat : changed0 / written0 (idempotence).

6 unit tests OK ; toutes réponses50–80 mots ; JSON/Q&R exacts ; aucun marqueur PT-BR ou formule interdite dans le contenu ajouté. La reconstruction HEAD → head + FAQ JSON-LD + corps + section visible = fichier corrigé octet par octet : tout hors ajout FAQ est inchangé.

## Build et invariant

`npm run build` : OK.
`npm run postbuild` : OK.

`node scripts/check-sitemap.mjs` : OK.
```
check-sitemap sitemap-blog.xml loc=46 min=1
check-sitemap sitemap-dynamic.xml loc=2464 min=1
check-sitemap sitemap-eletricista-norte-reparos.xml loc=21 min=1
check-sitemap sitemap-full-backup.xml loc=645 min=1
check-sitemap sitemap-images.xml loc=1 min=1
check-sitemap sitemap-index.xml loc=2 min=1
check-sitemap sitemap-pages.xml loc=191 min=1
check-sitemap sitemap-priority.xml loc=191 min=1
check-sitemap sitemap.xml loc=3486 min=1000
check-sitemap eletricista-norte-reparos-indexnow-urls.txt urls=3707 min=1000
check-sitemap OK
```

```
{"available": true, "targets": 30, "valid_faqpage": 30, "qr_identical": 30, "core_routes": 620, "core_html_served": 620, "core_with_faqpage": 612}
```

Core620/620 désigne les HTML servis de la whitelist, pas les620 FAQPage :612 core ont FAQPage et8 n’en ont pas, hors des30 cibles, donc non modifiés. Les30 cibles ont FAQPage et parité Q/R confirmés dans dist.

`git diff --check` : exit0. Diff source SHA256 : `7d89ac9bb74d03013e39f8df3360928f7b2ae109ac6822974c7381958789093f`. Aucun title/meta/canonical/robots/breadcrumb/footer/maillage/sitemap modifié. Tous les non-target conservent leurs octets HEAD.

## Commandes à rejouer après commit

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/test_enr_faqpage_jsonld_20261225.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/enr_faqpage_jsonld_20261225.py --check --no-report-write --audit-json=/Users/admin/norte-concurrents-2026-12-25/faqpage_gaps_20261225.json
git diff --check
```

## NON VÉRIFIÉ

Passage prévu : PR draft uniquement. HTTP, Preview, DOM, Production et Google Rich Results NON VÉRIFIÉS. Les FAQ existantes hors des30 cibles ne sont pas réparées. Merge = GO Filipe.

Tests post-commit : source HEAD avec blocs FAQ reconnus puis retirés exactement ; aucun contenu préexistant inconnu réécrit. Check et second apply post-commit : changed0, résiduels0.
