#!/usr/bin/env node
/**
 * spa-entry-rename.mjs — ENR (2026-12-15, même mécanisme que CNR).
 *
 * Vercel sert dist/public/index.html pour "/" avant tout rewrite. Pour servir
 * l'accueil prérendu (client/public/home.html, produit par
 * prerender-routes-enr.mjs --only=/) à "/", on renomme l'entrée SPA en
 * app.html (cible du rewrite final /(.*) -> /app) puis home.html devient
 * index.html. home.html est déplacé, pas copié : aucune URL /home servie.
 *
 * Idempotent : si app.html existe déjà et home.html est absent, ne fait rien.
 * Échoue si home.html manque alors que index.html est encore l'entrée SPA.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const dir = path.join(root, 'dist', 'public');
const index = path.join(dir, 'index.html');
const app = path.join(dir, 'app.html');
const home = path.join(dir, 'home.html');

if (!fs.existsSync(home)) {
  if (fs.existsSync(app)) {
    console.log('[spa-entry] déjà appliqué, no-op');
    process.exit(0);
  }
  console.error('[spa-entry] dist/public/home.html absent : accueil non prérendu');
  process.exit(1);
}
fs.renameSync(index, app);
fs.renameSync(home, index);
console.log('[spa-entry] index.html -> app.html ; home.html -> index.html');
