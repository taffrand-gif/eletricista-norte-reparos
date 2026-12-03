#!/usr/bin/env node
/**
 * dedupe-canonicals.mjs — ENR : canoniques croisés pour tuer la cannibalisation.
 *
 * Une page ENR qui a un jumeau sur eletricista-urgente.pt (même slug, même
 * intention) et qui perd la comparaison Search Console pointe son canonical
 * vers le site frère. Le pilier garde l'intention ; l'urgence ne gagne que sur
 * les slugs « urgente » ou sur domination mesurée (>= 5 impressions et >= 3x).
 *
 * Entrée : `scripts/dedupe-canonicals.txt` (slug<TAB>URL cible).
 * Passe postbuild sur `dist/public`. Idempotent. Échec si une page est absente.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const dir = path.join(root, 'dist', 'public');
const listFile = path.join(root, 'scripts', 'dedupe-canonicals.txt');

const CANON_RE = /<link\s+rel=["']canonical["'][^>]*>/i;
const HREF_RE = /href=["']([^"']*)["']/i;

if (!fs.existsSync(dir)) {
  console.error('[dedupe-canonicals] dist/public absent — lancer après vite build');
  process.exit(1);
}
if (!fs.existsSync(listFile)) {
  console.log('[dedupe-canonicals] aucune liste, rien à faire');
  process.exit(0);
}

const entries = fs
  .readFileSync(listFile, 'utf8')
  .split('\n')
  .map((l) => l.trimEnd())
  .filter((l) => l && !l.startsWith('#'))
  .map((l) => {
    const [slug, target] = l.split('\t');
    return { slug: slug.trim(), target: (target || '').trim() };
  });

function pagePath(slug) {
  const s = slug.replace(/^\/+|\/+$/g, '');
  for (const cand of [`${s}.html`, path.join(s, 'index.html'), s, path.join(s, 'index')]) {
    const p = path.join(dir, cand);
    if (fs.existsSync(p) && fs.statSync(p).isFile()) return p;
  }
  return null;
}

let replaced = 0;
let inserted = 0;
let unchanged = 0;
const missing = [];
const nohead = [];

for (const { slug, target } of entries) {
  if (!target) {
    console.error(`[dedupe-canonicals] cible vide pour ${slug}`);
    process.exit(1);
  }
  const p = pagePath(slug);
  if (!p) {
    missing.push(slug);
    continue;
  }
  let html = fs.readFileSync(p, 'utf8');
  const m = html.match(CANON_RE);
  if (m) {
    const h = m[0].match(HREF_RE);
    if (h && h[1] === target) {
      unchanged += 1;
      continue;
    }
    html = html.replace(CANON_RE, `<link rel="canonical" href="${target}">`);
    replaced += 1;
  } else {
    const head = html.match(/<head[^>]*>/i);
    if (!head) {
      nohead.push(slug);
      continue;
    }
    const at = head.index + head[0].length;
    html = `${html.slice(0, at)}\n  <link rel="canonical" href="${target}">${html.slice(at)}`;
    inserted += 1;
  }
  fs.writeFileSync(p, html);
}

console.log(
  `[dedupe-canonicals] pages=${entries.length} remplacees=${replaced} inserees=${inserted} deja_ok=${unchanged} absentes=${missing.length}`
);
if (missing.length) {
  console.error(`[dedupe-canonicals] ECHEC — pages absentes: ${missing.join(', ')}`);
  process.exit(1);
}
if (nohead.length) {
  console.error(`[dedupe-canonicals] ECHEC — sans <head>: ${nohead.join(', ')}`);
  process.exit(1);
}
