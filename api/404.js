/**
 * Catch-all ENR : remplace la rewrite `/(.*)` -> `/app`.
 * - URL React valide (liste blanche data/valid-routes.json) -> shell SPA (200).
 * - Sinon -> page 404 custom (dist/public/404.html) avec status 404.
 * Les fichiers statiques (pages pSEO) et les rewrites précédentes restent servis avant.
 * Liste blanche : `node --import tsx scripts/gen-valid-routes.ts` (--check dans le build).
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

const root = process.cwd();
const R = JSON.parse(readFileSync(join(root, 'data/valid-routes.json'), 'utf8'));
const NOT_FOUND = readFileSync(join(root, 'dist/public/404.html'), 'utf8');
let SHELL = '';
try { SHELL = readFileSync(join(root, 'dist/public/index.html'), 'utf8'); } catch { /* vide */ }

const statics = new Set(R.static);
const services = new Set(R.services);
const cities = new Set(R.cities);
const freguesias = new Map(R.freguesias.map((f) => f.split('|')));

function isReactRoute(path) {
  if (statics.has(path)) return true;
  const seg = path.slice(1);
  if (seg.includes('/')) return false;
  if (cities.has(seg)) return true; // /macedo-de-cavaleiros (RelatedCities)
  const parts = seg.split('-');
  if (parts.length < 2) return false;
  for (let i = 1; i < parts.length; i++) {
    const head = parts.slice(0, i).join('-');
    const tail = parts.slice(i);
    if (!services.has(head)) continue;
    const a = tail.join('-');
    if (cities.has(a)) return true; // /avarias-urgentes-braganca
    if (tail.length >= 2) {
      const f = tail[0], parent = tail.slice(1).join('-');
      if (freguesias.get(f) === parent) return true; // /<service>-<freguesia>-<parentCity>
    }
  }
  return false;
}

export default function handler(req, res) {
  const url = new URL(req.url, 'https://x');
  const path = decodeURIComponent(url.pathname).replace(/\/+$/, '') || '/';
  if (req.method !== 'GET' && req.method !== 'HEAD') { res.status(405).end(); return; }
  res.setHeader('Cache-Control', 'public, max-age=0, must-revalidate');
  if (SHELL && isReactRoute(path)) {
    res.setHeader('Content-Type', 'text/html; charset=utf-8');
    res.status(200).send(req.method === 'HEAD' ? '' : SHELL);
    return;
  }
  res.setHeader('Content-Type', 'text/html; charset=utf-8');
  res.setHeader('X-Robots-Tag', 'noindex');
  res.status(404).send(req.method === 'HEAD' ? '' : NOT_FOUND);
}
