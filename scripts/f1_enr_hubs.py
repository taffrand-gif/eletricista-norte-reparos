#!/usr/bin/env python3
"""F1 ENR (2026-12-10): open the blog -> service hub path.

Static HTML served from client/public (prerender snapshots). Rules 1-4 below, plus 5 (core list) and 6 (SPA footer) in core_transform/footer_transform:
1. blog articles with GSC traffic and no link to their cluster hub (audit
   _audit/2026-12-09-funnel-blog-money/matrice-proposee-ENR.csv) get one
   block before <section class="related">;
2. links to /quadros-eletricos-modernizacao (410) point to the live hub /quadros-eletricos.
3. ServiceHub prerenders (quadros-eletricos, avarias-urgentes, iluminacao): the stale
   price block ("Preços Indicativos", "Desde N€", "Preço base para ...") is aligned word
   for word on the current ServiceHub.tsx text. Unvalidated ranges are forbidden by
   20-BUSINESS-FACTS (pricing.unvalidated_service_ranges_publishable=false). A full
   re-render was rejected: the component links 15 city x service pages that 404.
4. /iluminacao FAQPage "Qual é a zona de cobertura?": "Cobrimos toda a região ... num raio
   de 130 km" replaced by the validated availability wording (coverage.public_wording_pt_pt).
Idempotent. usage: python3 scripts/f1_enr_hubs.py [--check]
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "client" / "public"

LABELS = {
    "/tomadas-interruptores": "tomadas e interruptores",
    "/quadros-eletricos": "quadros elétricos",
    "/instalacao-eletrica": "instalação elétrica",
    "/iluminacao": "iluminação",
    "https://eletricista-urgente.pt/curto-circuito": "reparação urgente de curto-circuito",
}

MAP = {
    'como-ligar-interruptor-duplo': '/tomadas-interruptores',  # 274 clics/28 j
    'como-ligar-interruptor-simples': '/tomadas-interruptores',  # 69 clics/28 j
    'como-saber-se-tomada-tem-terra': '/tomadas-interruptores',  # 41 clics/28 j
    'como-verificar-terra-instalacao': '/instalacao-eletrica',  # 29 clics/28 j
    'quadro-eletrico-barulho-causa': '/quadros-eletricos',  # 28 clics/28 j
    'tabela-preco-instalacao-eletrica-residencial': '/instalacao-eletrica',  # 27 clics/28 j
    'diferencial-dispara-sozinho-causa': '/quadros-eletricos',  # 25 clics/28 j
    'tomada-nao-funciona-causas-solucoes': '/tomadas-interruptores',  # 24 clics/28 j
    'como-instalar-interruptor': '/tomadas-interruptores',  # 20 clics/28 j
    'humidade-instalacao-eletrica': '/instalacao-eletrica',  # 17 clics/28 j
    'disjuntor-cai-maquina-lavar': '/quadros-eletricos',  # 14 clics/28 j
    'como-ligar-interruptor-e-tomada': '/tomadas-interruptores',  # 11 clics/28 j
    'disjuntor-dispara-constantemente': '/quadros-eletricos',  # 11 clics/28 j
    'cheiro-queimado-tomada-perigos': '/tomadas-interruptores',  # 10 clics/28 j
    'como-instalar-quadro-eletrico-garagem': '/quadros-eletricos',  # 10 clics/28 j
    'quanto-custa-mudar-quadro-eletrico': '/quadros-eletricos',  # 10 clics/28 j
    'avaria-quadro-eletrico-o-que-fazer': '/quadros-eletricos',  # 9 clics/28 j
    'como-instalar-tomada-eletrica': '/tomadas-interruptores',  # 8 clics/28 j
    'tomada-queimada-perigos-solucoes': '/tomadas-interruptores',  # 7 clics/28 j
    'como-escolher-disjuntor-certo': '/quadros-eletricos',  # 6 clics/28 j
    'instalacao-eletrica-casa-nova-guia': '/instalacao-eletrica',  # 6 clics/28 j
    'quando-trocar-instalacao-eletrica': '/instalacao-eletrica',  # 6 clics/28 j
    'como-instalar-candeeiro-teto': '/iluminacao',  # 4 clics/28 j
    'disjuntor-diferencial-dispara-causas': '/quadros-eletricos',  # 4 clics/28 j
    'como-instalar-iluminacao-jardim': '/iluminacao',  # 3 clics/28 j
    'como-instalar-lampada-inteligente': '/iluminacao',  # 3 clics/28 j
    'como-testar-diferencial-eletrico': '/quadros-eletricos',  # 3 clics/28 j
    'como-verificar-instalacao-eletrica-casa': '/instalacao-eletrica',  # 3 clics/28 j
    'cheiro-queimado-tomada-o-que-fazer': '/tomadas-interruptores',  # 2 clics/28 j
    'interruptor-click-luz-nao-acende': '/tomadas-interruptores',  # 2 clics/28 j
    'posso-mudar-tomada-eu-mesmo-portugal': '/tomadas-interruptores',  # 2 clics/28 j
    'quadro-eletrico-antigo-fusiveis-trocar': '/quadros-eletricos',  # 2 clics/28 j
    'como-instalar-candeeiro-teto-seguranca': '/iluminacao',  # 1 clics/28 j
    'como-instalar-fita-led': '/iluminacao',  # 1 clics/28 j
    'como-instalar-interruptor-wifi': '/tomadas-interruptores',  # 1 clics/28 j
    'como-instalar-tomada-exterior': '/tomadas-interruptores',  # 1 clics/28 j
    'como-instalar-tomada-inteligente-wifi': '/tomadas-interruptores',  # 1 clics/28 j
    'como-instalar-tomada-usb': '/tomadas-interruptores',  # 1 clics/28 j
    'como-verificar-quadro-eletrico': '/quadros-eletricos',  # 1 clics/28 j
    'diferencial-dispara-quando-chove': '/quadros-eletricos',  # 1 clics/28 j
    'disjuntor-cai-microondas-solucao': '/quadros-eletricos',  # 1 clics/28 j
    'disjuntor-dispara-sempre-causas-solucoes': '/quadros-eletricos',  # 1 clics/28 j
    'instalacao-eletrica-casa-pedra-granito': '/instalacao-eletrica',  # 1 clics/28 j
    'instalacao-videoporteiro-chaves': '/instalacao-eletrica',  # 1 clics/28 j
    'interruptor-aquece-causas-perigos': '/tomadas-interruptores',  # 1 clics/28 j
    'preparar-instalacao-eletrica-inverno-aquecimento': '/instalacao-eletrica',  # 1 clics/28 j
    'quadro-eletrico-quente-perigo': '/quadros-eletricos',  # 1 clics/28 j
    'tomada-preta-queimada-o-que-fazer': '/tomadas-interruptores',  # 1 clics/28 j
}

# F1b (2026-12-10): "panne" cluster of the audit. The keyword "avaria urgente" belongs to
# eletricista-urgente.pt (keyword split, Filipe 2026-12-10), so /avarias-urgentes stays
# noindex: wiring/DIY articles go to the ENR hub /instalacao-eletrica, short-circuit and
# damaged-wire articles to the EU page. guia-falha-energia excluded (EU target noindex).
MAP.update({
    "guia-cores-fios-eletricos": "/instalacao-eletrica",  # 179 clics/28 j
    "eletricidade-fio-azul-e-castanho": "/instalacao-eletrica",  # 22
    "cor-fios-eletricos": "/instalacao-eletrica",  # 20
    "qual-a-cor-do-fio-neutro-em-portugal": "/instalacao-eletrica",  # 3
    "cabo-rigido-vs-flexivel": "/instalacao-eletrica",  # 1
    "como-instalar-campainha-sem-fios": "/instalacao-eletrica",  # 6
    "aparelho-da-choque-causas-solucoes": "https://eletricista-urgente.pt/curto-circuito",  # 11
    "curto-circuito-causas-prevencao": "https://eletricista-urgente.pt/curto-circuito",  # 7
    "fio-derretido-causas-perigos": "https://eletricista-urgente.pt/curto-circuito",  # 7
    "aquecimento-cabos-eletricos": "https://eletricista-urgente.pt/curto-circuito",  # 5
    "fios-eletricos-expostos-riscos": "https://eletricista-urgente.pt/curto-circuito",  # 3
    "curto-circuito-cozinha-causas-solucoes": "https://eletricista-urgente.pt/curto-circuito",  # 2
})


START, END = "<!-- f1-hub:start -->", "<!-- f1-hub:end -->"
ANCHOR = '<section class="related"'
OLD_BLOCK = re.compile(re.escape(START) + r".*?" + re.escape(END) + r"\n", re.S)

HUB_FILES = ("quadros-eletricos.html", "avarias-urgentes.html", "iluminacao.html")
PRICE_RULES = [
    (re.compile(r'(ServiceHub\.tsx:(?:71|88)"[^>]*>)Desde \d+€(</span>)'), r"\1Orçamento por escrito\2"),
    (re.compile(r'(ServiceHub\.tsx:84"[^>]*>)Preços Indicativos(<)'), r"\1Como é definido o preço\2"),
    (re.compile(r'(ServiceHub\.tsx:92"[^>]*>)Preço base para [^<.]+\. Orçamento final após diagnóstico no local\.(<)'),
     r"\1O valor é definido após diagnóstico no local, com orçamento por escrito.\2"),
]
FAQ_OLD = ("Cobrimos toda a região de Trás-os-Montes num raio de 130 km, incluindo Bragança, Mirandela, "
           "Trás-os-Montes, Miranda do Douro")
FAQ_NEW = ("A disponibilidade é confirmada conforme a localização e a situação operacional. "
           "Intervimos em Trás-os-Montes, incluindo Bragança, Mirandela, Miranda do Douro")

DEAD = 'href="/quadros-eletricos-' + 'modernizacao"'
LIVE = 'href="/quadros-eletricos"'


def blog_block(hub):
    return ('%s<p class="hub-link" style="max-width:1200px;margin:1.5rem auto;padding:0 1.5rem">'
            'Prefere deixar o trabalho a um profissional? Veja o nosso serviço de '
            '<a href="%s">%s</a>, com orçamento por escrito antes de qualquer intervenção.</p>%s\n'
            % (START, hub, LABELS[hub], END))


def blog_transform(html, hub):
    html = OLD_BLOCK.sub("", html)
    anchor = ANCHOR if html.count(ANCHOR) == 1 else "</main>"
    if html.count(anchor) != 1:
        raise ValueError("anchor count %d" % html.count(anchor))
    return html.replace(anchor, blog_block(hub) + anchor, 1)


def page_transform(name, html):
    if name in HUB_FILES:
        for rx, rep in PRICE_RULES:
            html = rx.sub(rep, html)
    if name == "iluminacao.html":
        html = html.replace(FAQ_OLD, FAQ_NEW)
    if name != "quadros-eletricos-modernizacao.html":
        html = html.replace(DEAD, LIVE)
    return html


def transform(rel, html):
    """rel = path relative to client/public, e.g. blog/x.html"""
    if rel.startswith("blog/") and rel[5:-5] in MAP:
        html = blog_transform(html, MAP[rel[5:-5]])
    return page_transform(rel, html)


CORE = ROOT / "scripts" / "core-urls-enr.txt"
CORE_ADD = ["https://eletricista-norte-reparos.pt/quadros-eletricos",
            "https://eletricista-norte-reparos.pt/tomadas-interruptores"]
FOOTER = ROOT / "client" / "src" / "components" / "Footer.tsx"
_LI = '<li><a href="%s" className="text-gray-200 hover:text-white transition-colors">%s</a></li>'
FOOTER_INDENT = " "
FOOTER_RULES = [
    (_LI % ("/quadros-eletricos-" + "modernizacao", "Quadros Elétricos"),
     _LI % ("/quadros-eletricos", "Quadros Elétricos") + "\n" + FOOTER_INDENT
     + _LI % ("/tomadas-interruptores", "Tomadas e Interruptores")),
    (_LI % ("/iluminacao-led-profissional", "Iluminação LED"), _LI % ("/iluminacao", "Iluminação")),
]


def core_transform(text):
    """5. open the two hubs: core list read by curate-core-noindex.mjs (postbuild)."""
    lines = text.rstrip("\n").split("\n")
    for u in CORE_ADD:
        if u not in lines:
            i = next((k for k, x in enumerate(lines) if x > u), len(lines))
            lines.insert(i, u)
    return "\n".join(lines) + "\n"


def footer_transform(text):
    """6. SPA footer: 410/404 service links -> live hubs, plus /tomadas-interruptores."""
    for old, new in FOOTER_RULES:
        text = text.replace(old, new)
    return text


def main():
    check = "--check" in sys.argv
    changed = []
    for f, fn in ((CORE, core_transform), (FOOTER, footer_transform)):
        cur = f.read_text(encoding="utf-8")
        new = fn(cur)
        if new != cur:
            changed.append(f.relative_to(ROOT).as_posix())
            if not check:
                f.write_text(new, encoding="utf-8")
    for f in sorted(PUB.rglob("*.html")):
        rel = f.relative_to(PUB).as_posix()
        cur = f.read_text(encoding="utf-8")
        new = transform(rel, cur)
        if new != cur:
            changed.append(rel)
            if not check:
                f.write_text(new, encoding="utf-8")
    print("%s: %d files %s" % ("check" if check else "write", len(changed),
                                "to change" if check else "changed"))
    if check and changed:
        sys.exit(1)


if __name__ == "__main__":
    main()
