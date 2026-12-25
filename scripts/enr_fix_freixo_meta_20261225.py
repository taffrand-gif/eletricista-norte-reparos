#!/usr/bin/env python3
"""ENR 2026-12-25 — snapshot /eletricista-freixo-espada-cinta : aligne og:title/og:description/
twitter:title/twitter:description sur <title> et <meta name="description"> du snapshot
(le prerender copie le head générique de index.html). Idempotent.
Cause : snapshot ErrorBoundary committé 19/07 (postbuild --sync-assets ne régénère pas)."""
import re, sys, pathlib
F = pathlib.Path(__file__).resolve().parent.parent / "client/public/eletricista-freixo-espada-cinta.html"
h = F.read_text(encoding="utf-8")
title = re.search(r"<title>([^<]+)</title>", h)
desc = re.search(r'<meta name="description" content="([^"]+)"', h)
if not title or not desc:
    sys.exit("title/description introuvables")
t, d = title.group(1), desc.group(1)
n = 0
for prop in ("og:title", "twitter:title"):
    new, k = re.subn(rf'(<meta (?:property|name)="{prop}" content=")[^"]*(")', rf"\g<1>{t}\g<2>", h)
    h, n = new, n + k
for prop in ("og:description", "twitter:description"):
    new, k = re.subn(rf'(<meta (?:property|name)="{prop}" content=")[^"]*(")', lambda m: m.group(1) + d + m.group(2), h)
    h, n = new, n + k
F.write_text(h, encoding="utf-8")
print(f"freixo meta alignees: title={t!r} replacements={n}")
