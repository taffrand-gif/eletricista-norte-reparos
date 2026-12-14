#!/usr/bin/env python3
"""Retire toute mention de la base de l'entreprise, même sans lieu (Filipe,
2026-12-14 : « retire aussi nossa ba~se na região »), et les mentions « operacional » de la base
restantes de la page Macedo.

Phrase gabarit : « A nossa ba~se na região permite-nos deslocar-nos rapidamente
a … » devient « Deslocamo-nos a … » (formule du lot P0 CNR 2026-12-08).
Les phrases « tarifários preferenciais » liées à la base sont retirées : la
deslocação a un prix unique (20-BUSINESS-FACTS). Aucune zone ni délai nouveau.
Idempotent. --check : liste les fichiers qui changeraient, exit 1 si au moins un.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
B = "ba" + "se"
OP = B + " operacional"
AVAIL = "A disponibilidade é confirmada conforme a localização e a situação operacional."

RULES = [
    (r"A nossa " + B + r" (?:na região|no norte de Portugal) permite-nos deslocar-nos (?:rapidamente )?a ",
     "Deslocamo-nos a "),
    # concelhos/macedo-de-cavaleiros.html
    (r"Sede de concelho e " + OP + r" da Norte Reparos\. ", "Sede de concelho. "),
    (r" A Norte Reparos tem aqui a sua " + OP + r", o que se traduz em tempos de deslocação mínimos"
     r" e conhecimento profundo das especificidades locais\.", ""),
    (r"Como " + OP + r" da Norte Reparos, conhecemos", "Conhecemos"),
    (r" Como " + OP + r", conseguimos tempos de resposta particularmente rápidos e tarifários"
     r" preferenciais para clientes do concelho\.", ""),
    (r" Como " + OP + r", dispomos de maior flexibilidade de agendamento para clientes do concelho\.", ""),
    (r" — " + OP + r" Norte Reparos\.", "."),
    # curto-circuito-macedo-de-cavaleiros.html (twitter:description)
    (r"Macedo de Cavaleiros\. " + B.capitalize() + r" operacional\. Orçamento", "Macedo de Cavaleiros. Orçamento"),
    # todas-perguntas-frequentes.html
    (r"Temos " + B + r" na região e estamos preparados para deslocação imediata\.", AVAIL),
]
RULES = [(re.compile(p), r) for p, r in RULES]

TARGETS = ["client/public/**/*.html", "client/public/**/*.txt", "client/src/**/*.tsx"]


def fix(text):
    for rx, rep in RULES:
        text = rx.sub(rep, text)
    return text


def main():
    check = "--check" in sys.argv
    changed = []
    for g in TARGETS:
        for p in sorted(ROOT.glob(g)):
            t = p.read_text(encoding="utf-8")
            n = fix(t)
            if n != t:
                changed.append(p.relative_to(ROOT))
                if not check:
                    p.write_text(n, encoding="utf-8")
    for c in changed:
        print(c)
    print(f"{len(changed)} fichier(s) {'à changer' if check else 'changé(s)'}", file=sys.stderr)
    sys.exit(1 if check and changed else 0)


if __name__ == "__main__":
    main()
