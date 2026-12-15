#!/usr/bin/env python3
"""Retire « Grátis » du bouton WhatsApp flottant (aucune promesse de gratuité, Filipe 2026-12-15).

Source React : client/src/components/FloatingCTA.tsx ; les snapshots prérendus de
client/public portent le même libellé figé, corrigés par remplacement exact.
"""
import pathlib, sys

OLD = "💬 WhatsApp " + "Grátis"
NEW = "💬 WhatsApp"


def fix_for(name, text):
    if not (name.endswith(".html") or name.endswith(".tsx")):
        return text
    return text.replace(OLD, NEW)


def main():
    root = pathlib.Path(".")
    changed = 0
    for p in [root / "client/src/components/FloatingCTA.tsx", *sorted((root / "client/public").rglob("*.html"))]:
        t = p.read_text(encoding="utf-8")
        n = fix_for(str(p), t)
        if n != t:
            p.write_text(n, encoding="utf-8")
            changed += 1
    print(f"fichiers modifiés : {changed}")


if __name__ == "__main__":
    sys.exit(main())
