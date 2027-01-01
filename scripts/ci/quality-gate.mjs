#!/usr/bin/env node
// Garde-fou CI des sites React (CNR, ENR): types + lint avec plafond par fichier.
//
//   node scripts/ci/quality-gate.mjs                 # CI: échoue sur toute nouvelle erreur
//   node scripts/ci/quality-gate.mjs --tsc           # volet types seulement
//   node scripts/ci/quality-gate.mjs --eslint        # volet lint seulement
//   node scripts/ci/quality-gate.mjs --update        # régénère scripts/ci/quality-baseline.json
//
// Principe (ratchet): chaque couple fichier|code (tsc) ou fichier|règle (eslint) a un
// plafond dans la baseline. Le plafond peut baisser (on corrige) mais jamais monter.
// La baseline ne contient aucune ligne de code: elle se relit et se committe comme un
// diff. Ne jamais lancer --update dans la CI.
//
// Pourquoi: le 2027-01-01, origin/main avait 194 erreurs tsc (CNR) et 28 (ENR), et
// `npm run lint` ne démarrait plus (ESLint 9 + .eslintrc.json + plugin manquant).
// Plusieurs erreurs cachaient des bugs servis (SiteConfig.businessName, TransparencePrix.weekend).
// Interdire les nouvelles erreurs, pas exiger la dette à zéro d'un coup.
import { spawnSync } from "node:child_process";
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const require = createRequire(path.join(root, "package.json"));
const BASELINE = path.join(root, "scripts", "ci", "quality-baseline.json");
const LINT_DIRS = ["client/src", "shared"];
const argv = new Set(process.argv.slice(2));
const update = argv.has("--update");
const doTsc = !argv.has("--eslint");
const doLint = !argv.has("--tsc");
const rel = (p) => path.relative(root, p).split(path.sep).join("/");

function die(msg) {
  console.error(`[SETUP] ${msg}`);
  process.exit(2);
}

function bump(map, key) {
  map[key] = (map[key] || 0) + 1;
}

function compare(kind, actual, baseline) {
  const failures = [];
  let newCount = 0;
  for (const [k, n] of Object.entries(actual)) {
    const b = baseline[k] || 0;
    if (n > b) {
      failures.push(`${kind} ${k}: ${n} (baseline ${b})`);
      newCount += n - b;
    }
  }
  const reduced = Object.entries(baseline)
    .filter(([k, b]) => (actual[k] || 0) < b)
    .map(([k, b]) => `${kind} ${k}: ${actual[k] || 0} (baseline ${b})`);
  return { failures, reduced, newCount };
}

function runTsc() {
  const tscBin = require.resolve("typescript/bin/tsc");
  const r = spawnSync(process.execPath, [tscBin, "-p", "tsconfig.json", "--noEmit", "--pretty", "false",
    "--incremental", "false"], { cwd: root, encoding: "utf8" });
  const out = `${r.stdout || ""}${r.stderr || ""}`;
  const errors = {};
  const re = /^(.+?)\((\d+),\d+\): error (TS\d+):/gm;
  for (const m of out.matchAll(re)) bump(errors, `${m[1].split(path.sep).join("/")}|${m[3]}`);
  const total = Object.values(errors).reduce((a, b) => a + b, 0);
  if (r.status !== 0 && total === 0) die(`tsc rc=${r.status} sans erreur TS parsable:\n${out.slice(0, 2000)}`);
  return { errors, total };
}

function runEslint() {
  const bin = path.join(root, "node_modules", ".bin", process.platform === "win32" ? "eslint.cmd" : "eslint");
  if (!existsSync(bin)) die(`eslint introuvable: ${bin} (lancer npm ci)`);
  const tmp = mkdtempSync(path.join(os.tmpdir(), "eslint-"));
  const report = path.join(tmp, "eslint.json");
  try {
    const r = spawnSync(bin, [...LINT_DIRS, "--format", "json", "--output-file", report], {
      cwd: root, encoding: "utf8", shell: process.platform === "win32",
    });
    if (r.status !== 0 && !existsSync(report)) die(`eslint rc=${r.status}:\n${r.stdout}${r.stderr}`);
    const data = JSON.parse(readFileSync(report, "utf8"));
    const violations = {};
    let fatal = 0;
    for (const f of data) {
      for (const m of f.messages) {
        const rule = m.ruleId || "fatal";
        if (!m.ruleId) fatal++;
        bump(violations, `${rel(f.filePath)}|${rule}`);
      }
    }
    const total = Object.values(violations).reduce((a, b) => a + b, 0);
    if (fatal) die(`eslint: ${fatal} erreur(s) fatale(s) (config/parse), voir la sortie:\n${r.stdout}`);
    return { violations, total };
  } finally {
    rmSync(tmp, { recursive: true, force: true });
  }
}

const results = {};
if (doTsc) results.tsc = runTsc();
if (doLint) results.eslint = runEslint();

if (update) {
  if (process.env.CI) die("--update interdit en CI");
  const old = existsSync(BASELINE) ? JSON.parse(readFileSync(BASELINE, "utf8")) : {};
  const baseline = { _note: old._note };
  if (results.tsc) baseline.tsc = results.tsc.errors;
  else baseline.tsc = old.tsc || {};
  if (results.eslint) baseline.eslint = results.eslint.violations;
  else baseline.eslint = old.eslint || {};
  const sha = spawnSync("git", ["rev-parse", "--short", "HEAD"], { cwd: root, encoding: "utf8" }).stdout.trim();
  baseline._note = baseline._note && !/^Dette/.test(baseline._note)
    ? baseline._note
    : `Dette de types/lint au ${new Date().toISOString().slice(0, 10)} (${sha}). ` +
      "Plafond par fichier|code: il ne peut que baisser. Nouvelles erreurs = CI rouge. " +
      "Regénérer après correction: node scripts/ci/quality-gate.mjs --update (revue du diff obligatoire).";
  writeFileSync(BASELINE, `${JSON.stringify(baseline, null, 1)}\n`);
  const n = (results.tsc ? results.tsc.total : 0) + (results.eslint ? results.eslint.total : 0);
  console.log(`baseline écrite (${n} violation(s)) → ${rel(BASELINE)}`);
  process.exit(0);
}

if (!existsSync(BASELINE)) die(`baseline absente: ${rel(BASELINE)} (la créer avec --update, en revue)`);
const baseline = JSON.parse(readFileSync(BASELINE, "utf8"));
let failed = 0;
for (const [kind, key] of [["tsc", "errors"], ["eslint", "violations"]]) {
  if (!results[kind]) continue;
  const r = results[kind];
  const b = baseline[kind] || {};
  const { failures, reduced, newCount } = compare(kind, r[key], b);
  console.log(`${kind}: ${r.total} violation(s), ${r.total - newCount} connue(s) (baseline ${Object.values(b).reduce((a, c) => a + c, 0)}), ${newCount} nouvelle(s)`);
  for (const f of failures.slice(0, 50)) console.log(`  NOUVEAU ${f}`);
  if (failures.length > 50) console.log(`  … ${failures.length - 50} de plus`);
  for (const f of reduced.slice(0, 20)) console.log(`  réduit ${f} → régénérer la baseline (--update)`);
  failed += failures.length;
}
if (failed) {
  console.log(`FAIL: ${failed} entrée(s) au-dessus de la baseline. Corriger, ou si c'est une dette volontaire, justifier puis --update en revue.`);
  process.exit(1);
}
console.log("PASS_QUALITY (tsc + eslint dans le plafond baseline)");
