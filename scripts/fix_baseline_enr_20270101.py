#!/usr/bin/env python3
"""Resserrement baseline ENR (2027-01-01) : corrige les 4 pages client/public
signalées par check_static. Idempotent (--apply 2 fois = 0 changement).

Usage: python3 scripts/fix_baseline_enr_20270101.py [--check|--apply]
Exit 0 = rien à faire / appliqué ; 1 = --check a trouvé des motifs.
"""
import argparse
import re
import sys

ROOT = "client/public/"
RULES = [
    # F1 chevron résiduel après </style> (melhor-avaria-vila-real)
    ("melhor-avaria-vila-real.html", r'</style>\n> (?=<meta name="twitter:card")', '</style>\n'),
    # F2 description orpheline entre twitter:title et twitter:image (domotica)
    ("domotica-casa-inteligente.html",
     r'(<meta name="twitter:title"[^>]*>)\n[^\n<]+Ligue: 932 321 892\n(?=<meta name="twitter:image")', r'\1\n'),
    # F3 ancienne description orpheline après le viewport (abacas)
    ("eletricista-abacas.html",
     r'(<meta name="viewport"[^>]*>)\n[^\n<]+(?=\n?<(meta|link) )', r'\1'),
    # F4 <head> jamais fermé avant le contenu visible (aquecimento)
    ("aquecimento-eletrico-macedo.html", r'</style>(?=<div class="sticky-cta">)',
     '</style></head>\n<body>'),
]


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--check", action="store_true", help="liste sans écrire (défaut)")
    g.add_argument("--apply", action="store_true", help="écrit les corrections")
    a = ap.parse_args()
    todo = 0
    for name, pat, rep in RULES:
        f = ROOT + name
        t = open(f, encoding="utf-8").read()
        if re.search(pat, t) is None:
            continue
        todo += 1
        print(("FIXED " if a.apply else "TODO  ") + f)
        if a.apply:
            with open(f, "w", encoding="utf-8", newline="") as fh:
                fh.write(re.sub(pat, rep, t))
    mode = "applied" if a.apply else "check"
    print(f"{mode}: {todo} fichier(s) " + ("corrigé(s)" if a.apply else "à corriger"))
    return 0 if a.apply or todo == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
