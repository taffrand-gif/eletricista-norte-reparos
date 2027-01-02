#!/usr/bin/env python3
"""Lot copy ENR 2027-01-02 — séparer couverture téléphonique et déplacement.

Doctrine : « Resposta imediata » et les formulations évoquant une arrivée à la porte
sont interdites (30-CONTENT-DOCTRINE) ; 20-BUSINESS-FACTS.json fournit les seules
formulations autorisées. Aucun prix / zone / délai inventé.

Usage : python3 scripts/harmoniser_copy_enr_20270102.py [--check|--apply|--selftest] [--root DIR]
Idempotent : 2e --apply = 0 remplacement.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TELEFONE = "Atendimento telefónico 24h/24"
JANELA = "A janela de chegada é confirmada por telefone e depende da situação operacional"

# Paires exactes (avant -> après). Ordre significatif.
PAIRS = [
    ('aria-label="Resposta imediata" data-resposta-imediata="20270101"',
     f'aria-label="{TELEFONE}" data-resposta-imediata="20270101"'),
    ('<h2 style="margin-top:0">Resposta imediata</h2>',
     f'<h2 style="margin-top:0">{TELEFONE}</h2>'),
    ('<span class="badge">Resposta imediata — sem demora</span>',
     f'<span class="badge">{TELEFONE}</span>'),
    ('<p>Resposta imediata • ', f'<p>{TELEFONE} • '),
    ('Se preferir resposta imediata, ligue', 'Se preferir falar de imediato, ligue'),
    # arrivée à la porte
    ('Chegamos Confirmamos consigo a hora e o preço antes de sair',
     'Confirmamos consigo a hora e o preço antes de sair'),
    ('Ligamos para combinar o horario e chegamos dentro do mesmo dia sempre que possivel.',
     f'Ligamos para combinar o horário; {JANELA[0].lower() + JANELA[1:]}.'),
    ('priorizamos a chegada no tempo mais curto possível',
     JANELA[0].lower() + JANELA[1:]),
    ('priorizamos a deslocação no tempo mais curto possível',
     JANELA[0].lower() + JANELA[1:]),
    ('<strong>Chegamos rápido:</strong>', '<strong>Resposta ao telefone:</strong>'),
    ('<h4 style="margin: 10px 0; color: #333;">Chegamos Rápido</h4>',
     '<h4 style="margin: 10px 0; color: #333;">Resposta ao telefone</h4>'),
    ('Chegamos confirmamos consigo', 'Confirmamos consigo'),
    ('Tentamos sempre resolver no mesmo dia.', JANELA[0] + JANELA[1:] + '.'),
    # coquille
    ('por telefone por telefone', 'por telefone'),
]

FORBIDDEN_AFTER = ['Resposta imediata', 'Chegamos rápido', 'Chegamos Rápido', 'Chegamos Confirmamos', 'Chegamos à hora marcada', 'Tentamos sempre resolver no mesmo dia', 'chegamos dentro do mesmo dia',
                   'por telefone por telefone', 'no tempo mais curto possível']


REGEX_PAIRS = [
    (r"Chegamos em média Confirmamos consigo", "Confirmamos consigo"),
    (r"Diagnóstico no local sem compromisso\. Chegamos a ([A-Z][\wçãéíóúâêôõÁ-]+(?: [A-Z][\wçãéíóúâêôõÁ-]+)*) Confirmamos",
     r"Diagnóstico no local sem compromisso. Em \1, confirmamos"),
    (r"Chegamos em <strong>Atendimento confirmado por telefone</strong> a qualquer ponto da cidade\. "
     r"Em urgências, priorizamos a deslocação imediata com todo o equipamento profissional necessário\.",
     TELEFONE + " a qualquer ponto da cidade. " + JANELA + "."),
    (r"Chegamos à hora marcada\.", "Confirmamos consigo a hora marcada."),
    (r"curto-circuito\. Chegamos\. ", "curto-circuito. " + TELEFONE + ". "),
]
EXTRA_PAIRS = [
    ("<strong>Chegamos:</strong> Dizemos Atendimento confirmado por telefone? Mensagem direta, em minutos.",
     "<strong>Atendimento:</strong> Mensagem direta por telefone."),
]
import re as _re


def transform(text):
    n = 0
    for a, b in PAIRS + EXTRA_PAIRS:
        c = text.count(a)
        if c:
            text = text.replace(a, b)
            n += c
    for a, b in REGEX_PAIRS:
        text, k = _re.subn(a, b, text)
        n += k
    return text, n


def selftest():
    ok = True
    for a, b in PAIRS:
        t, n = transform(a)
        u, n2 = transform(t)
        good = (t == b and n == 1 and n2 == 0)
        print(("  OK " if good else "  FAIL"), "témoin", a[:60], "->", t[:60])
        ok &= good
    # témoin négatif : wording canonique intact
    neg = f'<p><strong>{JANELA}</strong> {TELEFONE}.</p>'
    t, n = transform(neg)
    print(("  OK " if (t == neg and n == 0) else "  FAIL"), "témoin négatif canonique intact")
    ok &= (t == neg and n == 0)
    print("SELFTEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main(argv):
    if "--selftest" in argv:
        return selftest()
    apply = "--apply" in argv
    root = argv[argv.index("--root") + 1] if "--root" in argv else ROOT
    pub = os.path.join(root, "client/public")
    files = changed = total = 0
    residual = 0
    for dp, _, fs in os.walk(pub):
        for f in fs:
            if not f.endswith(".html"):
                continue
            p = os.path.join(dp, f)
            t = open(p, encoding="utf-8").read()
            u, n = transform(t)
            files += 1
            total += n
            residual += sum(u.count(x) for x in FORBIDDEN_AFTER)
            if u != t:
                changed += 1
                if apply:
                    open(p, "w", encoding="utf-8").write(u)
    print(f"{changed} page(s) ; {total} remplacement(s) ; {residual} formulation(s) interdite(s) restante(s) ; {files} HTML")
    if not apply:
        return 1 if changed else 0
    return 1 if residual else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
