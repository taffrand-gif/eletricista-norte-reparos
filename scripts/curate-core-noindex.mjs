#!/usr/bin/env node
/**
 * curate-core-noindex.mjs — ENR : noindex des pages hors noyau.
 *
 * Noyau = les URLs qui ont reçu au moins une impression Search Console sur les
 * 28 derniers jours (instantané 2026-11-05 → 2026-11-30), plus l'accueil et
 * /blog. Liste versionnée : `scripts/core-urls-enr.txt` (737 URLs).
 *
 * Au 2026-12-03 : 3 868 fichiers HTML, 704 visibles en GSC, 3 164 jamais
 * affichés. Ces pages diluent le crawl et n'apportent ni appel ni valeur.
 *
 * Passe postbuild sur `dist/public/**\/*.html` :
 *   - page du noyau  -> doit rester indexable, sinon le build échoue ;
 *   - page hors noyau -> `<meta name="robots" content="noindex, follow">` ;
 *   - `app.html` (entrée SPA cible du rewrite `/(.*)`) -> jamais touchée.
 *
 * Idempotent. Options : --dir=<chemin> --dry-run.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const dirArg = args.find((a) => a.startsWith('--dir='));
const dryRun = args.includes('--dry-run');
const dir = dirArg ? path.resolve(dirArg.slice('--dir='.length)) : path.join(root, 'dist', 'public');
const listFile = path.join(root, 'scripts', 'core-urls-enr.txt');
const DOMAIN = 'https://eletricista-norte-reparos.pt';

// app.html = entrée SPA visée par le rewrite /(.*) -> /app : la noindexer
// noindexerait toutes les routes rendues côté client. index.html = accueil
// prérendu (spa-entry-rename.mjs), contrôlé comme « / » (doit rester indexable).
const SKIP = new Set(['app.html']);

const ROBOTS_RE = /<meta\s+name=["']robots["']\s+content=["']([^"']*)["'][^>]*>/i;

const norm = (u) => (u.length > 1 ? u.replace(/\/+$/, '') : u);

const keep = new Set(
  fs
    .readFileSync(listFile, 'utf8')
    .split('\n')
    .map((l) => l.trim())
    .filter(Boolean)
    .map((u) => norm(u.startsWith(DOMAIN) ? u.slice(DOMAIN.length) || '/' : u))
);
keep.add('/');
keep.add('/blog');

function walk(current, out) {
  for (const entry of fs.readdirSync(current, { withFileTypes: true })) {
    const full = path.join(current, entry.name);
    if (entry.isDirectory()) walk(full, out);
    else if (entry.isFile() && entry.name.endsWith('.html')) out.push(full);
  }
  return out;
}

if (!fs.existsSync(dir)) {
  console.error('[curate-core-noindex] dist/public absent — lancer après vite build');
  process.exit(1);
}

function urlFor(file) {
  const rel = path.relative(dir, file).split(path.sep).join('/');
  if (rel === 'index.html') return { rel, url: '/' };
  if (rel.endsWith('/index.html')) return { rel, url: `/${rel.slice(0, -'index.html'.length)}` };
  return { rel, url: `/${rel.slice(0, -'.html'.length)}` };
}

const files = walk(dir, []);
const coreFound = new Set();
const violations = [];
const noHead = [];
let injected = 0;
let merged = 0;
let alreadyNoindex = 0;
let skipped = 0;

for (const file of files) {
  const { rel, url } = urlFor(file);
  const key = norm(url);

  if (SKIP.has(rel)) {
    skipped += 1;
    continue;
  }

  let html = fs.readFileSync(file, 'utf8');

  if (keep.has(key)) {
    coreFound.add(key);
    const m = html.match(ROBOTS_RE);
    if (m && /noindex/i.test(m[1])) violations.push(rel);
    continue;
  }

  const m = html.match(ROBOTS_RE);
  if (m) {
    const all = [...html.matchAll(new RegExp(ROBOTS_RE.source, 'gi'))];
    if (all.length === 1 && /noindex/i.test(m[1])) {
      alreadyNoindex += 1;
      continue;
    }
    const keepNoFollow = all.some((x) => /nofollow/i.test(x[1]));
    const directive = keepNoFollow ? 'noindex, nofollow' : 'noindex, follow';
    let first = true;
    html = html.replace(new RegExp(ROBOTS_RE.source, 'gi'), () => {
      if (first) {
        first = false;
        return `<meta name="robots" content="${directive}">`;
      }
      return '';
    });
    merged += 1;
  } else {
    const head = html.match(/<head[^>]*>/i);
    if (!head) {
      noHead.push(rel);
      continue;
    }
    const at = head.index + head[0].length;
    html = `${html.slice(0, at)}\n  <meta name="robots" content="noindex, follow">${html.slice(at)}`;
    injected += 1;
  }
  if (!dryRun) fs.writeFileSync(file, html);
}

const coreMissing = [...keep].filter((u) => !coreFound.has(u));

// --- Curation des sitemaps : ne garder que des URLs du noyau -----------------
// `sitemap.xml` (déclaré dans robots.txt) listait 3 594 URLs dont 2 894
// désormais noindex : contradiction directe. On filtre chaque sitemap produit.
const normUrl = (u) => {
  let s = u.replace(/^https?:\/\/[^/]+/, '').replace(/\.html$/, '');
  return norm(s || '/');
};

let sitemapIn = 0;
let sitemapOut = 0;
const emptied = [];

if (!dryRun) {
  for (const name of fs.readdirSync(dir)) {
    if (!/^sitemap.*\.xml$/.test(name)) continue;
    if (name === 'sitemap-index.xml' || name === 'sitemap-images.xml') continue;
    const p = path.join(dir, name);
    const xml = fs.readFileSync(p, 'utf8');
    if (/<sitemapindex/.test(xml)) continue;
    const blocks = xml.match(/<url>[\s\S]*?<\/url>/g);
    if (!blocks) continue;
    const keptBlocks = blocks.filter((b) => {
      const m = b.match(/<loc>\s*([^<]+?)\s*<\/loc>/);
      return m ? keep.has(normUrl(m[1].trim())) : false;
    });
    sitemapIn += blocks.length;
    sitemapOut += keptBlocks.length;
    if (keptBlocks.length === 0) {
      emptied.push(name);
      continue;
    }
    const head = xml.slice(0, xml.indexOf('<url>'));
    const foot = xml.slice(xml.lastIndexOf('</url>') + '</url>'.length);
    fs.writeFileSync(p, `${head}${keptBlocks.join('\n')}${foot}`);
  }

  // Retire des index les sitemaps devenus vides.
  for (const name of ['sitemap-index.xml', 'sitemap.xml']) {
    const p = path.join(dir, name);
    if (!fs.existsSync(p)) continue;
    const xml = fs.readFileSync(p, 'utf8');
    if (!/<sitemapindex/.test(xml)) continue;
    let out = xml;
    for (const e of emptied) {
      out = out.replace(new RegExp(`\\s*<sitemap>\\s*<loc>[^<]*${e}[^<]*</loc>[\\s\\S]*?</sitemap>`, 'g'), '');
    }
    if (out !== xml) fs.writeFileSync(p, out);
  }
}

console.log(
  `[curate-core-noindex]${dryRun ? ' (dry-run)' : ''} html=${files.length} core=${coreFound.size}/${keep.size} ` +
    `noindex_new=${injected} noindex_merged=${merged} noindex_already=${alreadyNoindex} ` +
    `skipped=${skipped} missing_head=${noHead.length}`
);
if (sitemapIn) {
  console.log(
    `[curate-core-noindex] sitemaps: ${sitemapIn} URLs -> ${sitemapOut} conservees` +
      (emptied.length ? ` (vides: ${emptied.join(', ')})` : '')
  );
}
if (coreMissing.length) {
  console.log(`[curate-core-noindex] core absent de dist (routes SPA): ${coreMissing.length}`);
}
if (noHead.length) console.log(`[curate-core-noindex] sans <head>: ${noHead.join(', ')}`);

if (violations.length) {
  console.error(
    `[curate-core-noindex] ECHEC — ${violations.length} page(s) du noyau noindexee(s): ${violations.join(', ')}`
  );
  process.exit(1);
}
