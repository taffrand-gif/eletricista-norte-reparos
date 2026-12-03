#!/usr/bin/env python3
"""Injecte le modèle « page service » (bloc prix + CTA) sur 5 pages ENR."""
import os
import re
import sys

ROOT = "/Users/admin/work/Sites/_worktrees/t-service-enr-20261203/client/public"
MARKER = 'data-service-block="enr-2026-12"'

PRICE = (
    "Mão de obra 70 €/h + 30 € de deslocação (dias úteis, 09h–18h), TTC, IVA incluído. "
    "Fora desse horário, aos fins de semana e feriados: 100 €/h + 50 € de deslocação."
)
FOOT = (
    "Atendimento telefónico 24h/24, 7 dias por semana. "
    "A disponibilidade é confirmada conforme a localização e a situação operacional."
)

PAGES = {
    "quanto-custa-quadro-eletrico-novo.html": {
        "aria": "Pedir orçamento de quadro elétrico",
        "h2": "Pedir orçamento para quadro elétrico",
        "p": (
            "Substituímos quadros antigos e instalamos quadros novos com as proteções diferenciais "
            "adequadas à instalação. O trabalho é executado pela nossa equipa e assinado pelo Técnico "
            "Responsável inscrito na DGEG, <strong>TRIESP n.º 90062</strong>."
        ),
        "note": (
            "O valor final depende do número de circuitos, do estado da instalação e do material "
            "necessário. Orçamento por escrito antes de qualquer intervenção."
        ),
    },
    "carregador-veiculo-eletrico.html": {
        "aria": "Pedir orçamento de wallbox",
        "h2": "Pedir orçamento de wallbox",
        "p": (
            "Instalamos wallbox e carregadores para veículos elétricos em moradias e garagens, com a "
            "proteção diferencial adequada e ligação à potência contratada. Instalação executada pela "
            "nossa equipa e assinada pelo Técnico Responsável <strong>TRIESP n.º 90062</strong>."
        ),
        "note": (
            "O valor final depende da distância ao quadro, da potência contratada e do modelo de "
            "carregador. Orçamento por escrito antes de qualquer intervenção."
        ),
    },
    "precos.html": {
        "aria": "Pedir orçamento",
        "h2": "Pedir orçamento",
        "p": (
            "Estes são os valores que aplicamos: mão de obra e deslocação, TTC, IVA incluído. O "
            "orçamento é escrito antes de qualquer intervenção, para não haver surpresas no fim. "
            "Trabalho assinado, quando a lei o exige, pelo Técnico Responsável "
            "<strong>TRIESP n.º 90062</strong>."
        ),
        "note": "O valor final depende do trabalho a realizar. Orçamento por escrito antes de qualquer intervenção.",
    },
    "eletricista-braganca.html": {
        "aria": "Pedir orçamento em Bragança",
        "h2": "Pedir orçamento em Bragança",
        "p": (
            "Deslocamo-nos a Bragança e às freguesias do concelho. O trabalho é executado pela nossa "
            "equipa, com o Técnico Responsável <strong>TRIESP n.º 90062</strong> a assinar as "
            "intervenções que exigem termo de responsabilidade."
        ),
        "note": "O valor final depende do trabalho a realizar. Orçamento por escrito antes de qualquer intervenção.",
    },
    "tomadas-nao-funcionam-causa.html": {
        "aria": "Pedir intervenção em tomadas e interruptores",
        "h2": "Pedir intervenção em tomadas e interruptores",
        "p": (
            "Diagnosticamos tomadas que não funcionam, que faiscam ou que aquecem, e substituímos "
            "tomadas e interruptores. O trabalho é executado pela nossa equipa, com o Técnico "
            "Responsável <strong>TRIESP n.º 90062</strong>."
        ),
        "note": "O valor final depende da origem da avaria. Orçamento por escrito antes de qualquer intervenção.",
    },
}


def block(cfg):
    return f"""<section {MARKER} aria-label="{cfg['aria']}" style="background:linear-gradient(135deg,#fff7ed 0%,#fef3c7 100%);border:2px solid #dc2626;border-radius:10px;padding:22px 24px;margin:24px 0 28px 0;">
<h2 style="margin-top:0;border-bottom:none;padding-bottom:0;font-size:1.3rem;">{cfg['h2']}</h2>
<p style="margin-bottom:10px;">{cfg['p']}</p>
<p style="font-size:1.15rem;font-weight:700;color:#92400e;margin:6px 0 4px 0;">{PRICE}</p>
<p style="font-size:.92rem;color:#57534e;margin-bottom:14px;">{cfg['note']}</p>
<p style="margin:0;">
<a href="tel:+351932321892" onclick="if(window.trackTelClick)window.trackTelClick('+351932321892')" style="background:#dc2626;color:#fff;text-decoration:none;font-weight:700;padding:14px 22px;border-radius:8px;display:inline-block;margin:0 8px 8px 0;">📞 Ligar 932 321 892</a>
<a href="https://wa.me/351932321892" onclick="if(window.trackWhatsAppClick)window.trackWhatsAppClick('service-block')" style="background:#16a34a;color:#fff;text-decoration:none;font-weight:700;padding:14px 22px;border-radius:8px;display:inline-block;margin:0 0 8px 0;">💬 WhatsApp</a>
</p>
<p style="font-size:.88rem;color:#57534e;margin:10px 0 0 0;">{FOOT}</p>
</section>"""


SERVICE_LD = (
    '<script type="application/ld+json">{"@context":"https://schema.org","@type":"Service",'
    '"name":"Eletricista em Bragança","serviceType":"Instalação e reparação elétrica",'
    '"provider":{"@type":"Organization","name":"Norte Reparos","telephone":"+351932321892",'
    '"url":"https://eletricista-norte-reparos.pt/"},"areaServed":{"@type":"City","name":"Bragança"},'
    '"termsOfService":"Orçamento por escrito antes de qualquer intervenção."}</script>'
)


def main():
    done, skipped, problems = 0, 0, []
    for name, cfg in PAGES.items():
        p = os.path.join(ROOT, name)
        if not os.path.exists(p):
            problems.append((name, "absent"))
            continue
        h = open(p, encoding="utf-8").read()
        if MARKER in h:
            skipped += 1
            continue
        m = re.search(r"</h1>", h, re.I)
        if not m:
            problems.append((name, "pas de </h1>"))
            continue
        h = h[: m.end()] + "\n" + block(cfg) + h[m.end():]
        if name == "eletricista-braganca.html":
            i = h.rfind("</body>")
            if i != -1:
                h = h[:i] + SERVICE_LD + "\n" + h[i:]
        open(p, "w", encoding="utf-8").write(h)
        done += 1
    print("[service-blocks] pages=%d injectees=%d deja_ok=%d problemes=%d" % (len(PAGES), done, skipped, len(problems)))
    for x in problems:
        print("   ", x)
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
