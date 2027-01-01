# GATES — www → apex ENR (2027-01-01)
Demande Filipe 2027-01-01 14:26 UTC : « tu peux t'occuper deumento-de-potencia et de la redirection svp ». Branche : `lot-www-20270101` (depuis origin/main `1a7796d96f`).
## Constat mesuré (14:26 UTC)
- `www.eletricista-norte-reparos.pt/` → 200 (contenu identique à l'apex, canonical apex) : doublon d'hôte indexable.
- CNR (référence) : `www.canalizador-norte-reparos.pt/*` → 308 apex (réglage domaine Vercel) — pas de changement côté CNR.
## Changement
`vercel.json` : 1 règle en tête de `redirects` — `{"source": "/(.*)", "has": [{"type": "host", "value": "www.eletricista-norte-reparos.pt"}], "destination": "https://eletricista-norte-reparos.pt/$1", "statusCode": 301, "permanent": true}`.
## Checks (écrits avant le code)
| ID | CHECK | EXPECT | Preuve |
|---|---|---|---|
| W1 | JSON valide, 0 doublon de source | json.load OK | script |
| W2 | règle host unique, en 1re position | 1 | grep |
| W3 | ci:static | 0 problème, 0 hors baseline | `npm run ci:static` |
| W4 | build | exit 0 | `npm run build` |
| W5 | preview : www host | N/A (preview = autre host) → vérif prod après merge | — |
## Hors périmètre
CNR (déjà 308), DNS (non touché), pages autres que vercel.json.

## Constat corrigé (14:29 UTC)
Les 3 vercel.json contenaient DÉJÀ des règles `has host www` (`/(.*)` l.817/3146/2491, `/:path*`) : prod mesurée → tous les chemins www = 308 apex SAUF la racine `www.x.pt/` (et `/#…`) = 200. Changement réduit à une règle racine `"/"` explicite en 1re position.
