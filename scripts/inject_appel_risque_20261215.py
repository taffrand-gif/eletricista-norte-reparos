#!/usr/bin/env python3
"""Lot A (2026-12-15) : bloc d'appel au point de risque dans les articles blog ENR
les plus lus (GSC 28 j). Insertion idempotente entre marqueurs, avant la section
d'ancrage indiquée pour chaque article.

Règles : PT-PT, voix collective, aucune gratuité, aucune base, aucun délai,
aucun prix (le prix reste dans le CTA existant), zone Trás-os-Montes explicite.
"""
import pathlib, re, sys, urllib.parse

START, END = "<!-- appel-risque:start -->", "<!-- appel-risque:end -->"
TEL = "+351932321892"
TEL_TXT = "932 321 892"

# slug -> (texte du <h2> avant lequel insérer (début), titre, texte, lien service, texte du lien, sujet WhatsApp)
# Si le <h2> est le premier enfant d'une <section>, le bloc va avant la <section>.
SEG = "Antes de passar ao esquema: desligue o disjuntor e confirme a ausência de tensão."
COR = "A cor do fio não garante qual é a fase: confirme sempre com um detetor de tensão, com o disjuntor desligado."
EST = "Pode pedir uma estimativa indicativa: descreva o trabalho e envie fotos do quadro elétrico e das divisões."
ARTICLES = {
    "como-ligar-interruptor-duplo": ("Esquema de ligação (passo a passo)", SEG,
        "Se não tem a certeza de qual é a fase, o neutro e os retornos, ou se os fios estão sem cor ou danificados, não arrisque.",
        "/tomadas-interruptores", "tomadas e interruptores", "ligar um interruptor duplo"),
    "guia-cores-fios-eletricos": ("Como identificar fios sem cor", COR,
        "Em instalações antigas ou alteradas, as cores podem não corresponder à norma. Se tiver dúvidas, não arrisque.",
        "/instalacao-eletrica", "instalação elétrica", "identificar os fios da instalação"),
    "como-ligar-interruptor-simples": ("Esquema de interruptor simples", SEG,
        "Se não tem a certeza de qual é a fase e o retorno, ou se os fios estão sem cor ou danificados, não arrisque.",
        "/tomadas-interruptores", "tomadas e interruptores", "ligar um interruptor"),
    "luzes-piscam-em-casa-causas": ("🚨 Quando É Urgente?",
        "Luzes a piscar com cheiro a queimado, interruptor quente ou disjuntor a disparar? Desligue o circuito.",
        "Uma ligação solta pode aquecer. Não abra o quadro elétrico se não souber o que está a fazer.",
        "/iluminacao", "iluminação", "luzes que piscam em casa"),
    "quanto-custa-instalacao-eletrica-completa": ("3. Fatores que Influenciam o Preço",
        "Quer saber quanto custa na sua casa?", EST,
        "/instalacao-eletrica", "instalação elétrica", "uma instalação elétrica completa"),
    "como-saber-se-tomada-tem-terra": ("🚫 O Que Fazer se Não Tiver Terra?",
        "Tomada sem terra? Não improvise ligações.",
        "Instalar ou repor a ligação à terra implica trabalhar no quadro e nos circuitos. Se tiver dúvidas, não arrisque.",
        "/instalacao-eletrica", "instalação elétrica", "verificar a ligação à terra"),
    "como-instalar-estores-eletricos": ("🛠️ Passos da Instalação Elétrica",
        "Antes de ligar o motor do estore: desligue o disjuntor e confirme a ausência de tensão.",
        "Se precisa de um circuito novo ou não sabe identificar a fase e o neutro, não arrisque.",
        "/instalacao-eletrica", "instalação elétrica", "instalar estores elétricos"),
    "como-verificar-terra-instalacao": ("⚠️ Quando Chamar um Profissional?",
        "Medir a terra exige equipamento próprio e trabalho no quadro elétrico.",
        "Se a medição dá valores estranhos ou o diferencial não dispara no teste, não arrisque.",
        "/instalacao-eletrica", "instalação elétrica", "verificar a terra da instalação"),
    "quadro-eletrico-barulho-causa": ("⚠️ Quando é Perigoso",
        "Quadro a zumbir, quente ou com cheiro a queimado? Não abra o quadro.",
        "Se houver cheiro a queimado ou faíscas, desligue o disjuntor geral. Ligações soltas no quadro podem provocar incêndio.",
        "/quadros-eletricos", "quadros elétricos", "um quadro elétrico que faz barulho"),
    "preco-eletricista-portugal": ("❓ Perguntas Frequentes",
        "Precisa de um eletricista em Trás-os-Montes?", EST,
        "/precos", "tabela de preços", "um trabalho de eletricidade"),
    "como-instalar-motor-portao-eletrico": ("🛠️ Passos da Instalação Elétrica",
        "Antes de ligar o motor do portão: desligue o disjuntor e confirme a ausência de tensão.",
        "O motor precisa de um circuito protegido e de ligação à terra. Se não sabe identificar a fase e o neutro, não arrisque.",
        "/instalacao-eletrica", "instalação elétrica", "instalar um motor de portão"),
    "diferencial-dispara-sozinho-causa": ("✅ Como Resolver",
        "O diferencial volta a disparar? Não o force nem o troque por um maior.",
        "Um diferencial que dispara está a proteger contra uma fuga de corrente. Desligue os aparelhos e procure a causa com quem sabe.",
        "/quadros-eletricos", "quadros elétricos", "um diferencial que dispara"),
    "tabela-preco-instalacao-eletrica-residencial": ("Fatores que fazem variar o preço",
        "Quer saber quanto custa na sua casa?", EST,
        "/instalacao-eletrica", "instalação elétrica", "uma instalação elétrica"),
    "como-instalar-detetor-monoxido-carbono": ("🛠️ Instalação Passo a Passo",
        "Detetor ligado à corrente? Desligue o disjuntor antes de mexer nos fios.",
        "Os modelos ligados à rede exigem uma ligação segura à fase e ao neutro. Se tiver dúvidas, não arrisque.",
        "/instalacao-eletrica", "instalação elétrica", "instalar um detetor de monóxido de carbono"),
    "cor-fios-eletricos": ("4. Como identificar a cor certa", COR,
        "Em instalações antigas ou alteradas, as cores podem não corresponder à norma. Se tiver dúvidas, não arrisque.",
        "/instalacao-eletrica", "instalação elétrica", "identificar os fios da instalação"),
    "eletricidade-fio-azul-e-castanho": ("Como confirmar a fase e o neutro em segurança", COR,
        "Em instalações antigas, o azul e o castanho podem ter sido trocados. Se tiver dúvidas, não arrisque.",
        "/instalacao-eletrica", "instalação elétrica", "identificar a fase e o neutro"),
    "tomada-nao-funciona-causas-solucoes": ("🛠️ Soluções Profissionais",
        "Tomada sem corrente, quente ou com marcas pretas? Desligue o disjuntor antes de a abrir.",
        "Uma tomada queimada ou com fios soltos pode provocar incêndio. Se não tem a certeza do que está a fazer, não arrisque.",
        "/tomadas-interruptores", "tomadas e interruptores", "uma tomada que não funciona"),
    "quanto-custa-certificacao-eletrica": ("❓ Perguntas Frequentes",
        "Precisa de certificar a instalação em Trás-os-Montes?",
        "Pode pedir uma estimativa indicativa: descreva a casa e envie fotos do quadro elétrico.",
        "/instalacao-eletrica", "instalação elétrica", "certificar a instalação elétrica"),
    "como-instalar-interruptor": ("Checklist de segurança antes de mexer", SEG.replace("passar ao esquema", "mexer no interruptor"),
        "Se não tem a certeza de qual é a fase e o retorno, ou se os fios estão sem cor ou danificados, não arrisque.",
        "/tomadas-interruptores", "tomadas e interruptores", "instalar um interruptor"),
    "como-ligar-interruptor-e-tomada": ("Esquema conceptual", SEG,
        "Se não tem a certeza de qual é a fase, o neutro e o retorno, ou se a caixa não tem espaço para os fios, não arrisque.",
        "/tomadas-interruptores", "tomadas e interruptores", "ligar um interruptor e uma tomada"),
}

# Titre interne visible aux lecteurs, renommé (Filipe 2026-12-15).
RENAME_OLD = "<h2>Maillage do " + "cluster"
RENAME_NEW = "<h2>Artigos relacionados"

BTN = ("display:inline-block;background:#ea580c;color:#fff;border-radius:999px;"
       "padding:11px 18px;margin:4px 8px 4px 0;text-decoration:none;font-weight:700;white-space:nowrap")
BTN_WA = ("display:inline-block;background:#fff;color:#15803d;border:2px solid #16a34a;border-radius:999px;"
          "padding:9px 16px;margin:4px 8px 4px 0;text-decoration:none;font-weight:700;white-space:nowrap")


def block(titulo, texto, svc, svc_txt, assunto):
    msg = urllib.parse.quote(f"Olá, preciso de ajuda para {assunto} (Trás-os-Montes).")
    icon = "📋" if texto.startswith("Pode pedir uma estimativa") else "⚠️"
    return (
        f'{START}<aside data-appel-risque="1" style="background:#fff7ed;border:1px solid #fed7aa;'
        f'border-left:6px solid #ea580c;border-radius:12px;padding:18px 20px;margin:28px 0">'
        f'<p style="margin:0 0 8px;font-weight:700">{icon} {titulo}</p>'
        f'<p style="margin:0 0 12px">{texto} Em Trás-os-Montes, a nossa equipa faz este trabalho '
        f'com orçamento por escrito antes de qualquer intervenção, sem surpresas na fatura.</p>'
        f'<p style="margin:0"><a href="tel:{TEL}" style="{BTN}">📞 Ligar {TEL_TXT}</a>'
        f'<a href="https://wa.me/{TEL[1:]}?text={msg}" style="{BTN_WA}">💬 Enviar fotos por WhatsApp</a></p>'
        f'<p style="margin:10px 0 0;font-size:15px">Serviço: <a href="{svc}">{svc_txt}</a>.</p>'
        f'</aside>{END}\n'
    )


def anchor_pos(text, h2_start, name):
    hits = [m for m in re.finditer(r"<h2[^>]*>", text) if text[m.end():].lstrip().startswith(h2_start)]
    if len(hits) != 1:
        raise SystemExit(f"ancre absente ou multiple ({len(hits)}) dans {name} : {h2_start}")
    pos = hits[0].start()
    sec = re.search(r"<section[^>]*>\s*$", text[:pos])
    return sec.start() if sec else pos


def fix_for(name, text):
    if not name.endswith(".html"):
        return text
    text = text.replace(RENAME_OLD, RENAME_NEW)
    m = re.search(r"client/public/blog/([^/]+)\.html$", name)
    if not m or m.group(1) not in ARTICLES:
        return text
    h2_start, *rest = ARTICLES[m.group(1)]
    text = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n?", "", text, flags=re.S)
    pos = anchor_pos(text, h2_start, name)
    return text[:pos] + block(*rest) + text[pos:]


def main():
    for p in sorted(pathlib.Path("client/public").rglob("*.html")):
        t = p.read_text(encoding="utf-8")
        n = fix_for(str(p), t)
        if n != t:
            p.write_text(n, encoding="utf-8")
            print("modifié", p)


if __name__ == "__main__":
    sys.exit(main())
