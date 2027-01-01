/**
 * Génère data/valid-routes.json : routes React valides (wouter) pour api/404.
 * - static : paths exacts d'App.tsx (hors commentaires, hors routes à params)
 * - services / cities : slugs de shared/cityServiceMatrix (route /:service-:city)
 * - freguesias : {slug, parent} de CITIES avec parentCity (route /:service-:freguesia-:parentCity)
 * Usage : npx tsx scripts/gen-valid-routes.ts [--check]
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { SERVICES_ } from '../shared/cityServiceMatrix';
import { CITIES } from '../shared/serviceConfig';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const app = readFileSync(join(root, 'client/src/App.tsx'), 'utf8').split('\n');
const statics = new Set<string>();
for (const l of app) {
  if (l.includes('{/*') || l.includes('REMOVED')) continue;
  const m = /<Route\s+path=(?:\{)?["']([^"']+)["']/.exec(l);
  if (m && !m[1].includes(':')) statics.add(m[1]);
}
const out = {
  static: [...statics].sort(),
  services: [...new Set(SERVICES_.map((s: any) => s.slug))].sort(),
  cities: [...new Set(CITIES.map((c: any) => c.slug))].sort(),
  freguesias: [...new Set(CITIES.filter((c: any) => c.parentCity).map((c: any) => {
    const parent = CITIES.find((x: any) => x.name === c.parentCity && !x.parentCity);
    if (!parent) throw new Error(`parentCity sans ville : ${c.slug} -> ${c.parentCity}`);
    return `${c.slug}|${parent.slug}`;
  }))].sort(),
};
if (out.static.length < 60) throw new Error('App.tsx : moins de 60 routes statiques, parsing cassé');
const file = join(root, 'data/valid-routes.json');
const json = JSON.stringify(out, null, 1) + '\n';
if (process.argv.includes('--check')) {
  const cur = readFileSync(file, 'utf8');
  if (cur !== json) { console.error('valid-routes.json désynchronisé : npx tsx scripts/gen-valid-routes.ts'); process.exit(1); }
  console.log('valid-routes.json OK', out.static.length, 'statiques,', out.services.length, 'services,', out.cities.length, 'villes,', out.freguesias.length, 'freguesias');
} else {
  writeFileSync(file, json);
  console.log('écrit data/valid-routes.json', out.static.length, out.services.length, out.cities.length, out.freguesias.length);
}
