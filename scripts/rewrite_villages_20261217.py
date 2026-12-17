#!/usr/bin/env python3
"""Lot villages ENR (2026-12-17): rewrite 25 village pages on the Vila Real model (#807, #808).

Rule (Filipe 2026-12-17): client/src/data/freguesias.ts decides the concelho; a name found in
several concelhos stays untouched. Villages of the Macedo de Cavaleiros concelho get no concelho
section. Data: scripts/villages_data_20261217.json (links checked 200 + indexable in production).
Prices come from _governance/20-BUSINESS-FACTS.json (pricing). No delay, no free offer, no base,
no distance. Idempotent: the body sits between cidade markers and is rebuilt on every run.
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

DATA = Path(__file__).with_name("villages_data_20261217.json")
START, END = "<!-- cidade:start -->", "<!-- cidade:end -->"
TEL = "+351932321892"
OR = "#FF6B35"

PRECO = ("70 €/hora + 30 € de deslocação em dias úteis (9h–18h); "
         "100 €/hora + 50 € de deslocação à noite, aos fins de semana e feriados (valores com IVA)")
ORC = "orçamento por escrito antes de qualquer intervenção, sem surpresas na fatura"

DESC_SERV = {
    "Avarias elétricas": "Falta de luz numa divisão, disjuntor que não rearma, tomadas mortas: localizamos a origem e reparamos.",
    "Quadros elétricos": "Substituição de quadros antigos com fusíveis por disjuntores e diferencial, reorganização de circuitos.",
    "Instalação elétrica": "Instalação nova ou remodelação em casa, apartamento ou loja, com cabos e proteções adequados.",
    "Tomadas e interruptores": "Novas tomadas, tomadas com terra, interruptores simples, duplos e de escada.",
    "Iluminação LED": "Troca de iluminação antiga por LED, novos pontos de luz e iluminação exterior.",
    "Inspeção e certificação": "Preparação da instalação para a inspeção; Ficha Eletrotécnica e Termo de Responsabilidade mediante orçamento.",
}

CARD = "background:#fff;padding:18px;border-radius:8px;border:1px solid #eee"
LINK = f"color:{OR};font-weight:bold;text-decoration:none"
BTN = ("display:inline-block;padding:14px 26px;border-radius:50px;font-size:17px;"
       "font-weight:bold;text-decoration:none;margin:8px;color:#fff;white-space:nowrap")


def load():
    return json.loads(DATA.read_text(encoding="utf-8"))


def faq(c):
    n = c["name"]
    fr = [x[1] for x in c["freg"]][:6]
    cn = c["cname"]
    if fr and cn:
        lst = f"{', '.join(fr[:-1])} ou {fr[-1]}" if len(fr) > 1 else fr[0]
        a3 = f"Sim. Intervimos em {n} e nas outras freguesias do concelho de {cn}, como {lst}, com a mesma deslocação."
    else:
        a3 = (f"Sim. Intervimos em {n} e arredores. A disponibilidade é confirmada conforme a localização "
              "e a situação operacional.")
    return [
        (f"Quanto custa um eletricista em {n}?",
         f"Em {n} aplicamos a mesma grelha de toda a região: {PRECO}. "
         "Os materiais são orçamentados à parte. Fazemos sempre " + ORC + "."),
        (f"Atendem fora do horário normal em {n}?",
         "Sim. Atendemos 24h/7 dias, incluindo noites, fins de semana e feriados, "
         "com a tarifa de 100 €/hora + 50 € de deslocação. A disponibilidade é confirmada "
         "conforme a localização e a situação operacional."),
        ("Trabalham nas freguesias à volta?", a3),
        ("Posso enviar fotos antes de marcar?",
         "Sim. Pelo WhatsApp (932 321 892) pode enviar fotos do quadro, da tomada ou da avaria. "
         "Quando as fotos o permitem, damos uma estimativa indicativa; o valor final segue o orçamento por escrito."),
        ("Que garantia e documentos recebo?",
         "Os equipamentos e peças têm a garantia do fabricante. A fatura é emitida com NIF. "
         "Quando a instalação o exige, emitimos Ficha Eletrotécnica e Termo de Responsabilidade mediante orçamento."),
    ]


def body(c):
    n = c["name"]
    wa = "https://wa.me/351932321892?text=" + quote(f"Olá, preciso de um eletricista em {n}.", safe="")
    btns = (f'<a href="tel:{TEL}" style="{BTN};background:{OR}">📞 Ligar 932 321 892</a>\n'
            f'<a href="{wa}" style="{BTN};background:#25D366">💬 Enviar fotos por WhatsApp</a>')
    cards = "\n".join(
        f'<div style="{CARD}"><h3 style="margin:0 0 8px"><a href="{h}" style="{LINK}">{t}</a></h3>'
        f'<p style="margin:0;line-height:1.55">{DESC_SERV[t]}</p></div>' for h, t in c["serv"])
    sec = []
    if c["prob"]:
        probs = "\n".join(f'<li><a href="{h}" style="{LINK}">{t}</a></li>' for h, t in c["prob"])
        sec.append(f"""<section style="max-width:920px;margin:30px auto;padding:0 20px">
<h2 style="color:{OR}">Problemas elétricos frequentes</h2>
<p style="line-height:1.6">Se o problema envolve cheiro a queimado, faíscas ou um diferencial que dispara sem parar, desligue o circuito no quadro e não volte a ligá-lo antes de uma verificação.</p>
<ul style="line-height:1.9">
{probs}
</ul>
</section>""")
    if c["cname"] and (c["freg"] or c["concelho"]):
        inner = []
        if c["freg"]:
            inner.append('<p style="line-height:1.9">' + " · ".join(
                f'<a href="{h}" style="color:{OR};text-decoration:none">{x}</a>' for h, x in c["freg"]) + "</p>")
        if c["concelho"]:
            inner.append(f'<p><a href="{c["concelho"]}" style="{LINK}">Eletricista no concelho de {c["cname"]}</a></p>')
        sec.append(f"""<section style="max-width:920px;margin:30px auto;padding:0 20px">
<h2 style="color:{OR}">Outras freguesias do concelho de {c["cname"]}</h2>
{chr(10).join(inner)}
</section>""")
    faqs = "\n".join(
        f'<details style="margin:10px 0;padding:15px;border:1px solid #ddd;border-radius:8px;background:#fafafa">'
        f'<summary style="font-weight:bold;cursor:pointer;color:{OR}">{q}</summary>'
        f'<p style="margin-top:10px;line-height:1.6">{a}</p></details>' for q, a in faq(c))
    extra = "\n".join(sec)
    return f"""{START}
<header class="header">
<h1>Eletricista em {n}</h1>
<p>Avarias, quadros elétricos, instalações e certificação em {n} e arredores</p>
</header>
<main>
<section style="background:{OR}10;border:2px solid {OR};border-radius:12px;padding:25px;margin:30px auto;max-width:920px">
<p style="font-size:17px;line-height:1.6;margin:0">A nossa equipa de eletricistas intervém em {n} e arredores para avarias, quadros elétricos, tomadas, iluminação e instalações completas. Preços: {PRECO}. Fazemos sempre {ORC}.</p>
<p style="margin:15px 0 0;text-align:center">
{btns}
</p>
</section>
<section style="max-width:920px;margin:30px auto;padding:0 20px">
<h2 style="color:{OR}">O que fazemos em {n}</h2>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px">
{cards}
</div>
</section>
{extra}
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
<h2 style="color:{OR}">Perguntas frequentes — eletricista em {n}</h2>
{faqs}
</section>
<section style="background:{OR}15;border:2px solid {OR};padding:30px;border-radius:12px;margin:30px auto;max-width:920px;text-align:center">
<h2 style="color:{OR};margin-top:0">Precisa de um eletricista em {n}?</h2>
<p>Atendemos 24h/7 dias, incluindo noites, fins de semana e feriados. {ORC[0].upper() + ORC[1:]}.</p>
{btns}
</section>
</main>
{END}"""


def fix(h, c):
    n = c["name"]
    title = f"Eletricista em {n} · Avarias, Quadros e Instalações | Norte Reparos"
    desc = (f"Eletricista em {n} e arredores: avarias, quadros elétricos, tomadas, iluminação e instalações. "
            "70 €/h + 30 € deslocação (dias úteis). Orçamento por escrito. 932 321 892.")
    if START in h:
        h = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda m: body(c), h, count=1, flags=re.S)
    else:
        m = re.search(r'<header class="header">.*?</main>', h, re.S)
        if not m:
            raise SystemExit("anchor <header>..</main> not found: " + c["page"])
        h = h[:m.start()] + body(c) + h[m.end():]
    h = re.sub(r"<title>[^<]*</title>", lambda m: f"<title>{title}</title>", h, count=1)
    h = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + desc, h, count=1)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + title, h, count=1)
    h = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + desc, h, count=1)

    def ld(m):
        d = json.loads(m.group(1))
        for g in d.get("@graph", []):
            if g.get("@type") == "FAQPage":
                g["mainEntity"] = [{"@type": "Question", "name": q,
                                    "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq(c)]
            if g.get("@type") == "Service" and "offers" in g:
                g["offers"]["description"] = f"Mão de obra e deslocação em {n}: " + PRECO + "."
            if g.get("@type") == "LocalBusiness":
                g["name"] = "Norte Reparos — Eletricista"
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "</script>"
    h = re.sub(r'<script type="application/ld\+json">(\{"@context":"https://schema.org","@graph":\[\{"@type":"WebSite".*?)</script>',
               ld, h, count=1, flags=re.S)
    return h


def fix_for(name, text, _data=None):
    """Interface for lot_manifest.py: name = repo-relative path."""
    data = _data or load()
    for c in data.values():
        if name == "client/public" + c["page"] + ".html":
            return fix(text, c)
    return text


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    data = load()
    changed = 0
    for c in data.values():
        rel = "client/public" + c["page"] + ".html"
        p = root / rel
        old = p.read_text(encoding="utf-8")
        new = fix_for(rel, old, data)
        if new != old:
            p.write_text(new, encoding="utf-8")
            changed += 1
    print(f"changed {changed}/{len(data)}")


if __name__ == "__main__":
    main()
