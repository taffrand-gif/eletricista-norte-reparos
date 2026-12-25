#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
out="$root/_audit/2026-12-25-enr-titles-money"
mkdir -p "$out/regen"
cd "$root"
printf '[1/5] normalizer run 1\n'
python3 scripts/enr_money_titles_20261225.py | tee "$out/regen/run1.log"
find client/public -type f -print0 | sort -z | xargs -0 shasum -a 256 > "$out/regen/run1.sha256"
printf '[2/5] normalizer run 2 (must be zero diff)\n'
python3 scripts/enr_money_titles_20261225.py | tee "$out/regen/run2.log"
find client/public -type f -print0 | sort -z | xargs -0 shasum -a 256 > "$out/regen/run2.sha256"
diff -u "$out/regen/run1.sha256" "$out/regen/run2.sha256" > "$out/regen/idempotence.diff"
printf 'normalizer two-run differences: 0\n'
printf '[3/5] metadata audit\n'
python3 scripts/audit_titles_enr_20261225.py --out="$out/after-metadata"
printf '[4/5] asset references and build/tests\n'
if [ -d dist/public/assets ]; then
  node scripts/prerender-routes-enr.mjs --sync-assets
else
  printf 'dist/public/assets absent; asset sync skipped (no build yet)\n'
fi
npm run build > "$out/build.log" 2>&1
npm test > "$out/test.log" 2>&1
printf '[5/5] final served metadata audit\n'
python3 scripts/audit_titles_enr_20261225.py --out="$out/after"
printf 'verification complete\n'
