#!/usr/bin/env python3
"""ENR 2026-12-26 — résidus après fix_garantia_pagamentos_20261226 (contrôle parent).

Sources : 20-BUSINESS-FACTS.json@2026-12-26 (pricing 70/30-100/50 TTC ; payments ;
warranty fabricant) + 30-CONTENT-DOCTRINE R145 (pas de délai garanti, « resposta rápida » interdit).
- footer « … com orçamento por escrito, tempos de resposta rápidos e preços fixos. »
  -> « … com orçamento por escrito e preços publicados. »
- « Em {Ville}, garantimos resposta em <strong>Atendimento confirmado por telefone</strong> »
  -> « Em {Ville}, a janela de chegada é confirmada por telefone. »
- blog md « Preços fixos mensais/anuais » (offre inexistante) -> ligne supprimée
- blog md ancienne grille Z3 « tabelados por zonas … 80€/h … preços fixos 110/150€ » -> grille canonique, forfaits non sourcés retirés
- « Não publicamos preços fixos » (négation factuelle) conservé.
Usage : --check | --apply
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = [
    (re.compile(r",\s*tempos? de resposta r[aá]pid[ao]s? e preços? fixos\."), ", com preços publicados."),
    (re.compile(r"garantimos resposta em <strong>Atendimento confirmado por telefone</strong>"),
     "a janela de chegada é confirmada por telefone."),
    (re.compile(r"- \*\*Preços fixos\*\* mensais/anuais - Previsibilidade orçamental\n"), ""),
    (re.compile(r"a empresa são tabelados por zonas\. Para Bragança \(Zona 3\), a deslocação é de 30€ e o preço-hora "
                r"da mão de obra é 80€/h\. Exemplos de preços fixos: desentupimento a partir de 110€, busca de fuga "
                r"a partir de 150€, reparação urgente a partir de 110€\. "),
     "a empresa seguem a grille publicada: em dias úteis (09h–18h), 70 €/h + 30 € de deslocação; à noite, fins de "
     "semana e feriados, 100 €/h + 50 € de deslocação. "),
]
RESID = re.compile(r"tempos? de resposta r[aá]pid|garantimos resposta em|preço-hora da mão de obra é 80|a partir de 110€")


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("--check", "--apply"):
        print("usage: --check | --apply")
        return 2
    apply = sys.argv[1] == "--apply"
    n = 0
    for p in list(ROOT.glob("client/public/**/*.html")) + list(ROOT.glob("client/src/pages/blog/*.md")) + list(ROOT.glob("content/blog/*.md")):
        s = p.read_text(encoding="utf-8")
        new = s
        for rx, rep in RULES:
            new = rx.sub(rep, new)
        if new != s:
            n += 1
            if apply:
                p.write_text(new, encoding="utf-8", newline="")
    left = []
    for p in list(ROOT.glob("client/public/**/*.html")) + list(ROOT.glob("client/src/pages/blog/*.md")) + list(ROOT.glob("content/blog/*.md")):
        if RESID.search(p.read_text(encoding="utf-8")):
            left.append(str(p.relative_to(ROOT)))
    print(f"changed={n} residu={len(left)} apply={apply}", left[:5])
    return 0 if not left else 2


if __name__ == "__main__":
    raise SystemExit(main())
