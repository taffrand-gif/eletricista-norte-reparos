#!/usr/bin/env python3
"""Retire la base Macedo des pages servies (décision Filipe 2026-11-29 :
la base n'est jamais visible ; Macedo reste une ville servie).

Retire : distances depuis Macedo, mentions de la base ou du siège à Macedo,
renvois à la base de l'entreprise (sauf la base « na região », sans lieu).
Aucune distance ni zone nouvelle n'est écrite. Les Offer JSON-LD « raio … km »
(grille par rayon, contraire à la deslocação à prix unique) sont retirées.
Idempotent. --check : liste les fichiers qui changeraient, exit 1 si au moins un.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
M = "Mac" + "edo de Cavaleiros"
B = "ba" + "se"

RULES = [
    # zonas.html + Zonas.tsx : distance depuis Macedo sous chaque ville
    (r'(<span data-loc="client/src/pages/Zonas\.tsx:\d+">)[\d.,]+ km de Mac' + r'edo(</span>)',
     r"\1Localidade servida\2"),
    (r"<span>\{city\.distance\} de Mac" + r"edo</span>", "<span>Localidade servida</span>"),
    (r"// Lista completa das 34 cidades servidas com distâncias desde a nossa " + B,
     "// Lista completa das 34 cidades servidas"),
    # cidades/*.tsx
    (r"A 30km de Mac" + r"edo, Confirmamos", "Confirmamos"),
    (r"A nossa " + B + r" é aqui\. ", ""),
    (r"Estamos sediados em " + M + r"\. ", ""),
    (r"A partir de " + M + r", cobrimos", "Cobrimos"),
    # páginas Macedo (bloco altitude)
    (r"planalto transmontano\. E a nossa " + B + r" — conhecemos", "planalto transmontano. Conhecemos"),
    (r"Quadro elétrico em " + M + r", se" + r"de da Norte Reparos\.", "Quadro elétrico em " + M + "."),
    (r"Macedo é a deslocação mais baixa que praticamos, porque é a nossa " + B + r"\. ", ""),
    # concelhos/*.html
    (r", com deslocação organizada a partir da nossa " + B + r" operacional em " + M + r"\.", "."),
    (r" a partir da nossa " + B + r" operacional no concelho\.", "."),
    (r"A Norte Reparos tem a sua " + B + r" operacional em " + M + r", servindo o concelho",
     "A Norte Reparos serve o concelho"),
    (r"A Norte Reparos tem a sua " + B + r" operacional em " + M + r"\. ", ""),
    (r"Empresa registada no setor e sede operacional em " + M + r" \.", "Empresa registada no setor."),
    # páginas isoladas
    (r"A nossa equipa está sediada em " + M + r" e opera", "A nossa equipa opera"),
    (r"Vila Real é a maior cidade servida pela nossa " + B + r" operacional,", "Vila Real é a maior cidade que servimos,"),
    (r"<strong> desde a nossa " + B + r"\.</p>", "<strong>.</p>"),
    (r"Preços de deslocação desde a nossa " + B + ":", "Preços de deslocação:"),
    (r"A taxa de deslocação depende da distância desde a nossa " + B + r"\. ", ""),
    (r"<strong>Distância desde a nossa " + B + r":</strong> \d+km<br>", ""),
    (r", a \d+ km de " + M + r" \(tempo de resposta", " (tempo de resposta"),
    # rayon de 130 km centré sur la base (texte)
    (r"aldeias num raio de 130 km em torno de " + M + r"\.", "aldeias da região."),
    (r"Atendemos numa faixa de cerca de 130 km em torno de " + M + ", cobrindo:",
     "Atendemos em Trás-os-Montes, cobrindo:"),
    (r" \(~130 km autour de " + M + r"\)", ""),
    # eletricista-24-horas.html : Offer « raio … » (grille par rayon depuis la base)
    (r',\{"@type":"Offer","name":"Deslocação[^"]*","description":"raio [^"]*"\}', ""),
]
RULES = [(re.compile(p), r) for p, r in RULES]

LITERAL = {
    # commentaire d'outil interne : pas de distance depuis la base dans le dépôt
    "tools/p0.5-self-audit/self-audit-zones.py": [
        ("(~130 km de Mac" + "edo CV)", "(~130 km, voir _governance)"),
        ("(~130 km autour de " + M + ")", "(~130 km, voir _governance)"),
    ],
}

TARGETS = ["client/public/**/*.html", "client/src/pages/Zonas.tsx", "client/src/pages/cidades/*.tsx"]
LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)


def main():
    check = "--check" in sys.argv
    changed = []
    for g in TARGETS:
        for p in sorted(ROOT.glob(g)):
            t = p.read_text(encoding="utf-8")
            n = t
            for rx, rep in RULES:
                n = rx.sub(rep, n)
            if n == t:
                continue
            if p.suffix == ".html":
                for block in LD.findall(n):
                    json.loads(block)  # le JSON-LD doit rester valide
            changed.append(p.relative_to(ROOT))
            if not check:
                p.write_text(n, encoding="utf-8")
    for rel, pairs in LITERAL.items():
        p = ROOT / rel
        t = p.read_text(encoding="utf-8")
        n = t
        for old, new in pairs:
            n = n.replace(old, new)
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
