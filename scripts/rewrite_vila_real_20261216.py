#!/usr/bin/env python3
"""Lot Vila Real ENR (2026-12-16): rewrite the /eletricista-vila-real page.

Target query: "eletricista vila real" (GSC 28 d: position 6.5 for the page, 9.5 for the query).
Replaces the templated <header>/<main> body, the title/og tags and the FAQPage JSON-LD.
Prices come from _governance/20-BUSINESS-FACTS.json (pricing). No delay, no free offer, no base.
Idempotent: the rewritten body sits between vila-real markers and is rebuilt on every run.
"""
import json
import re
import sys
from pathlib import Path

PAGE = "client/public/eletricista-vila-real.html"
START, END = "<!-- vila-real:start -->", "<!-- vila-real:end -->"
TEL = "+351932321892"
WA = "https://wa.me/351932321892?text=" + "Ol%C3%A1%2C%20preciso%20de%20um%20eletricista%20em%20Vila%20Real."
OR = "#FF6B35"

TITLE = "Eletricista em Vila Real · Avarias, Quadros e Instalações | Norte Reparos"
DESC = ("Eletricista em Vila Real e freguesias do concelho: avarias, quadros elétricos, "
        "tomadas, iluminação e instalações. 70 €/h + 30 € deslocação (dias úteis). "
        "Orçamento por escrito. 932 321 892.")
H1 = "Eletricista em Vila Real"

PRECO = ("70 €/hora + 30 € de deslocação em dias úteis (9h–18h); "
         "100 €/hora + 50 € de deslocação à noite, aos fins de semana e feriados (valores com IVA)")
ORC = "orçamento por escrito antes de qualquer intervenção, sem surpresas na fatura"

SERVICOS = [
    ("/eletricista-avaria-eletrica-vila-real", "Avarias elétricas",
     "Falta de luz numa divisão, disjuntor que não rearma, tomadas mortas: localizamos a origem e reparamos."),
    ("/eletricista-quadro-eletrico-vila-real", "Quadros elétricos",
     "Substituição de quadros antigos com fusíveis por disjuntores e diferencial, reorganização de circuitos."),
    ("/instalacao-eletrica-vila-real", "Instalação elétrica",
     "Instalação nova ou remodelação em casa, apartamento ou loja, com cabos e proteções adequados."),
    ("/eletricista-tomada-interruptor-vila-real", "Tomadas e interruptores",
     "Novas tomadas, tomadas com terra, interruptores simples, duplos e de escada."),
    ("/eletricista-iluminacao-led-vila-real", "Iluminação LED",
     "Troca de iluminação antiga por LED, novos pontos de luz e iluminação exterior."),
    ("/certificacao-certiel-vila-real", "Inspeção e certificação",
     "Preparação da instalação para a inspeção; Ficha Eletrotécnica e Termo de Responsabilidade mediante orçamento."),
]

PROBLEMAS = [
    ("/disjuntor-disparar-vila-real", "Disjuntor ou diferencial a disparar"),
    ("/cheiro-queimado-vila-real", "Cheiro a queimado numa tomada ou no quadro"),
    ("/curto-circuito-vila-real", "Curto-circuito"),
    ("/quadro-antigo-vila-real", "Quadro elétrico antigo, com fusíveis"),
]

FREGUESIAS = [
    ("/eletricista-mateus", "Mateus"), ("/eletricista-folhadela", "Folhadela"),
    ("/eletricista-arroios", "Arroios"), ("/eletricista-torgueda", "Torgueda"),
    ("/eletricista-parada-de-cunhos", "Parada de Cunhos"), ("/eletricista-lordelo", "Lordelo"),
    ("/eletricista-andraes", "Andrães"), ("/eletricista-campea", "Campeã"),
    ("/eletricista-mondroes", "Mondrões"), ("/eletricista-vila-marim", "Vila Marim"),
    ("/eletricista-abacas", "Abaças"), ("/eletricista-guiaes", "Guiães"),
]

FAQ = [
    ("Quanto custa um eletricista em Vila Real?",
     f"Em Vila Real aplicamos a mesma grelha de toda a região: {PRECO}. "
     "Os materiais são orçamentados à parte. Fazemos sempre " + ORC + "."),
    ("Atendem fora do horário normal em Vila Real?",
     "Sim. Atendemos 24h/7 dias, incluindo noites, fins de semana e feriados, "
     "com a tarifa de 100 €/hora + 50 € de deslocação. A disponibilidade é confirmada "
     "conforme a localização e a situação operacional."),
    ("Trabalham nas freguesias à volta da cidade?",
     "Sim. Intervimos na cidade de Vila Real e nas freguesias do concelho, como Mateus, Folhadela, "
     "Arroios, Torgueda, Parada de Cunhos ou Campeã, com a mesma deslocação."),
    ("Posso enviar fotos antes de marcar?",
     "Sim. Pelo WhatsApp (932 321 892) pode enviar fotos do quadro, da tomada ou da avaria. "
     "Quando as fotos o permitem, damos uma estimativa indicativa; o valor final segue o orçamento por escrito."),
    ("Que garantia e documentos recebo?",
     "Os equipamentos e peças têm a garantia do fabricante. A fatura é emitida com NIF. "
     "Quando a instalação o exige, emitimos Ficha Eletrotécnica e Termo de Responsabilidade mediante orçamento."),
]

CARD = "background:#fff;padding:18px;border-radius:8px;border:1px solid #eee"
LINK = f"color:{OR};font-weight:bold;text-decoration:none"
BTN = ("display:inline-block;padding:14px 26px;border-radius:50px;font-size:17px;"
       "font-weight:bold;text-decoration:none;margin:8px;color:#fff;white-space:nowrap")


def body():
    cards = "\n".join(
        f'<div style="{CARD}"><h3 style="margin:0 0 8px"><a href="{h}" style="{LINK}">{t} em Vila Real</a></h3>'
        f'<p style="margin:0;line-height:1.55">{d}</p></div>' for h, t, d in SERVICOS)
    probs = "\n".join(f'<li><a href="{h}" style="{LINK}">{t}</a></li>' for h, t in PROBLEMAS)
    fregs = " · ".join(f'<a href="{h}" style="color:{OR};text-decoration:none">{n}</a>' for h, n in FREGUESIAS)
    faq = "\n".join(
        f'<details style="margin:10px 0;padding:15px;border:1px solid #ddd;border-radius:8px;background:#fafafa">'
        f'<summary style="font-weight:bold;cursor:pointer;color:{OR}">{q}</summary>'
        f'<p style="margin-top:10px;line-height:1.6">{a}</p></details>' for q, a in FAQ)
    return f"""{START}
<header class="header">
<h1>{H1}</h1>
<p>Avarias, quadros elétricos, instalações e certificação na cidade e no concelho de Vila Real</p>
</header>
<main>
<section style="background:{OR}10;border:2px solid {OR};border-radius:12px;padding:25px;margin:30px auto;max-width:920px">
<p style="font-size:17px;line-height:1.6;margin:0">A nossa equipa de eletricistas intervém em Vila Real e nas freguesias do concelho para avarias, quadros elétricos, tomadas, iluminação e instalações completas. Preços: {PRECO}. Fazemos sempre {ORC}.</p>
<p style="margin:15px 0 0;text-align:center">
<a href="tel:{TEL}" style="{BTN};background:{OR}">📞 Ligar 932 321 892</a>
<a href="{WA}" style="{BTN};background:#25D366">💬 Enviar fotos por WhatsApp</a>
</p>
</section>
<section style="max-width:920px;margin:30px auto;padding:0 20px">
<h2 style="color:{OR}">O que fazemos em Vila Real</h2>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px">
{cards}
</div>
</section>
<section style="max-width:920px;margin:30px auto;padding:0 20px">
<h2 style="color:{OR}">Problemas elétricos frequentes</h2>
<p style="line-height:1.6">Se o problema envolve cheiro a queimado, faíscas ou um diferencial que dispara sem parar, desligue o circuito no quadro e não volte a ligá-lo antes de uma verificação.</p>
<ul style="line-height:1.9">
{probs}
</ul>
</section>
<section style="max-width:920px;margin:30px auto;padding:0 20px">
<h2 style="color:{OR}">Freguesias do concelho de Vila Real</h2>
<p style="line-height:1.9">{fregs}</p>
<p><a href="/concelhos/vila-real" style="{LINK}">Ver o concelho de Vila Real</a></p>
</section>
<section style="max-width:920px;margin:30px auto;padding:0 20px">
<h2 style="color:{OR}">Como funciona</h2>
<ol style="line-height:1.8">
<li>Ligue para o 932 321 892 ou envie fotos por WhatsApp.</li>
<li>Quando as fotos o permitem, damos uma estimativa indicativa.</li>
<li>Antes de começar, recebe o orçamento por escrito.</li>
<li>No fim, recebe a fatura com NIF.</li>
</ol>
</section>
<section style="max-width:920px;margin:30px auto;padding:0 20px">
<h2 style="color:{OR}">Perguntas frequentes — eletricista em Vila Real</h2>
{faq}
</section>
<section style="background:{OR}15;border:2px solid {OR};padding:30px;border-radius:12px;margin:30px auto;max-width:920px;text-align:center">
<h2 style="color:{OR};margin-top:0">Precisa de um eletricista em Vila Real?</h2>
<p>Atendemos 24h/7 dias, incluindo noites, fins de semana e feriados. {ORC[0].upper() + ORC[1:]}.</p>
<a href="tel:{TEL}" style="{BTN};background:{OR}">📞 Ligar 932 321 892</a>
<a href="{WA}" style="{BTN};background:#25D366">💬 Enviar fotos por WhatsApp</a>
</section>
</main>
{END}"""


def faq_ld():
    return [{"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in FAQ]


def fix(h):
    if START in h:
        h = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda m: body(), h, count=1, flags=re.S)
    else:
        m = re.search(r'<header class="header">.*?</main>', h, re.S)
        if not m:
            sys.exit("anchor <header>..</main> not found")
        h = h[:m.start()] + body() + h[m.end():]
    h = re.sub(r"<title>[^<]*</title>", f"<title>{TITLE}</title>", h, count=1)
    h = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + DESC, h, count=1)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + TITLE, h, count=1)
    h = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + DESC, h, count=1)

    def ld(m):
        d = json.loads(m.group(1))
        for g in d.get("@graph", []):
            if g.get("@type") == "FAQPage":
                g["mainEntity"] = faq_ld()
            if g.get("@type") == "Service" and "offers" in g:
                g["offers"]["description"] = "Mão de obra e deslocação em Vila Real: " + PRECO + "."
            if g.get("@type") == "LocalBusiness":
                g["name"] = "Norte Reparos — Eletricista"
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "</script>"
    h = re.sub(r'<script type="application/ld\+json">(\{"@context":"https://schema.org","@graph":\[\{"@type":"WebSite".*?)</script>',
               ld, h, count=1, flags=re.S)
    return h


def fix_for(name, text):
    """Interface for lot_manifest.py: only the target page changes."""
    return fix(text) if name == PAGE else text


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    p = root / PAGE
    old = p.read_text(encoding="utf-8")
    new = fix(old)
    if new != old:
        p.write_text(new, encoding="utf-8")
    print("changed" if new != old else "unchanged", PAGE)


if __name__ == "__main__":
    main()
