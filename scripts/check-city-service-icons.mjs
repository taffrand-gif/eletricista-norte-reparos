#!/usr/bin/env node
// Garde-fou: une page ville qui rend <service.icon /> doit avoir un icon:
// sur chaque entree du tableau services. Sinon React leve l'erreur #130
// (Element type is invalid) et la page affiche l'ErrorBoundary.
import fs from "node:fs";
import path from "node:path";

const dir = path.resolve(import.meta.dirname, "../client/src/pages/cidades");
const files = fs.readdirSync(dir).filter((name) => name.endsWith(".tsx"));
const bad = [];

for (const name of files) {
  const source = fs.readFileSync(path.join(dir, name), "utf8");
  if (!source.includes("service.icon")) continue;
  source.split("\n").forEach((line, index) => {
    if (/\{\s*title:/.test(line)) bad.push(`${name}:${index + 1}`);
  });
}

if (bad.length > 0) {
  console.error("Entrees de services sans icon (React #130):");
  for (const entry of bad) console.error(`  ${entry}`);
  process.exit(1);
}

console.log(`check-city-service-icons OK (${files.length} fichiers)`);
