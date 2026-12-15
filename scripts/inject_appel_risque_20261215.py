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

# slug -> (ancre : début exact de la section avant laquelle insérer, titre, texte, lien service, ancre du lien, sujet WhatsApp)
ARTICLES = {
    "como-ligar-interruptor-duplo": (
        '<section id="esquema">',
        "Antes de passar ao esquema: desligue o disjuntor e confirme a ausência de tensão.",
        "Se não tem a certeza de qual é a fase, o neutro e os retornos, ou se os fios estão sem cor ou danificados, não arrisque.",
        "/tomadas-interruptores", "tomadas e interruptores",
        "ligar um interruptor duplo",
    ),
}

BTN = ("display:inline-block;background:#ea580c;color:#fff;border-radius:999px;"
       "padding:11px 18px;margin:4px 8px 4px 0;text-decoration:none;font-weight:700;white-space:nowrap")
BTN_WA = ("display:inline-block;background:#fff;color:#15803d;border:2px solid #16a34a;border-radius:999px;"
          "padding:9px 16px;margin:4px 8px 4px 0;text-decoration:none;font-weight:700;white-space:nowrap")


def block(titulo, texto, svc, svc_txt, assunto):
    msg = urllib.parse.quote(f"Olá, preciso de ajuda para {assunto} (Trás-os-Montes).")
    return (
        f'{START}<aside data-appel-risque="1" style="background:#fff7ed;border:1px solid #fed7aa;'
        f'border-left:6px solid #ea580c;border-radius:12px;padding:18px 20px;margin:28px 0">'
        f'<p style="margin:0 0 8px;font-weight:700">⚠️ {titulo}</p>'
        f'<p style="margin:0 0 12px">{texto} Em Trás-os-Montes, a nossa equipa faz este trabalho '
        f'com orçamento por escrito antes de qualquer intervenção, sem surpresas na fatura.</p>'
        f'<p style="margin:0"><a href="tel:{TEL}" style="{BTN}">📞 Ligar {TEL_TXT}</a>'
        f'<a href="https://wa.me/{TEL[1:]}?text={msg}" style="{BTN_WA}">💬 Enviar fotos por WhatsApp</a></p>'
        f'<p style="margin:10px 0 0;font-size:15px">Serviço: <a href="{svc}">{svc_txt}</a>.</p>'
        f'</aside>{END}\n'
    )


def fix_for(name, text):
    m = re.search(r"client/public/blog/([^/]+)\.html$", name)
    if not m or m.group(1) not in ARTICLES:
        return text
    anchor, *rest = ARTICLES[m.group(1)]
    text = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n?", "", text, flags=re.S)
    if text.count(anchor) != 1:
        raise SystemExit(f"ancre absente ou multiple dans {name} : {anchor}")
    return text.replace(anchor, block(*rest) + anchor, 1)


def main():
    for slug in ARTICLES:
        p = pathlib.Path(f"client/public/blog/{slug}.html")
        t = p.read_text(encoding="utf-8")
        n = fix_for(str(p), t)
        if n != t:
            p.write_text(n, encoding="utf-8")
            print("modifié", p)


if __name__ == "__main__":
    sys.exit(main())
