#!/usr/bin/env python3
"""Réécritures déterministes ENR, décision Filipe du 2026-12-26.

Source, lue intégralement : _governance/20-BUSINESS-FACTS.json
warranty.manufacturer_warranty_only=true ; warranty.labor_warranty_months=0 ;
payments.accepted=[dinheiro, Multibanco, MB Way, transferência bancária, cartão] ;
pricing.arrival_window_wording_pt_pt ; 30-CONTENT-DOCTRINE.md R145.

Usage : python3 scripts/fix_garantia_pagamentos_20261226.py --check
        python3 scripts/fix_garantia_pagamentos_20261226.py --apply
        python3 scripts/fix_garantia_pagamentos_20261226.py --self-test
--check retourne 1 si un fichier doit changer, 2 si un contrôle source échoue.
Aucun merge, push, déploiement ni suppression de fichier. Retour arrière :
git revert <commit>. Les générateurs actuels recopient/synchronisent la source ;
scripts/service-blocks.py et prerender-piliers-enr-piliers.mjs ne produisent
aucune des mentions garantie/paiement traitées ici.
"""
from __future__ import annotations

import argparse
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import sys
import tempfile
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
PAYMENT = "Aceitamos dinheiro, Multibanco, MB Way, transferência bancária e cartão."
WARRANTY = "Os equipamentos e peças têm a garantia do fabricante."
MANUFACTURER = "garantia do fabricante"
WRITTEN = "fatura com NIF e garantia do fabricante nos equipamentos e peças"
ARRIVAL = "A janela de chegada é confirmada por telefone e depende da situação operacional."
PHONE = "falamos sempre consigo ao telefone"
# Les motifs de contrôle ne matchent pas leurs propres littéraux versionnés.
BAD_ROOT = "garanti" + "z"
BAD = (BAD_ROOT, "resposta rápida", "garantia escrita", "garantia por escrito",
       "garantia de mão de obra", "garantia de mão-de-obra", "IVA isento", "Preços Fixos")


def replace_exact(text: str, old: str, new: str) -> str:
    return text.replace(old, new)


def transform(text: str) -> str:
    # Règle 1 : phrase longue connue, texte, meta et chaînes JSON-LD incluses.
    text = replace_exact(text, "Sim, 2 anos garantia e fatura com NIF. MB Way e cartão aceites.",
                         "Sim, fatura com NIF. " + PAYMENT + " " + WARRANTY)
    # Règle 4 : suppression précise, pas de garantie substituée au travail.
    text = re.sub(r"\bTrabalho executado com garantia\.?\s*", "", text, flags=re.I)
    # Règle 5 : documents promis sans nouvelle promesse.
    text = re.sub(r"garantia\s+(?:escrita|por escrito)", WRITTEN, text, flags=re.I)
    text = replace_exact(text, "As Nossas Garantias — Por Escrito", "Fatura com NIF e garantia do fabricante")
    text = re.sub(r"Garantias\s*[—-]\s*Por Escrito", "Fatura com NIF e garantia do fabricante", text, flags=re.I)
    # Règle 3 : aucune garantie commerciale Norte pour la main-d'œuvre.
    text = re.sub(r"garantia\s+(?:de\s+)?m[ãa]o[-\s]de[-\s]obra(?=\s*(?:<|\.|$))", WARRANTY, text, flags=re.I)
    text = replace_exact(text, "Sim, todos os serviços têm garantia de 12 meses para mão-de-obra e 24 meses para materiais fornecidos por nós.",
                         "Sim. " + WARRANTY)
    # Durées : aucune garantie Norte ni durée fabricante non documentée.
    text = re.sub(r"Garantia\s*2\s*anos\s+garantia", "Garantia do fabricante", text, flags=re.I)
    text = re.sub(r"\bgarantia\s+(?:de\s+)?\d+(?:\s*[-–]\s*\d+)?\s*(?:anos?|meses?)\b", MANUFACTURER, text, flags=re.I)
    text = re.sub(r"\b\d+(?:\s*[-–]\s*\d+)?\s*(?:anos?|meses?)\s+garantia\b", MANUFACTURER, text, flags=re.I)
    text = re.sub(r"\b(?:12\s*[-–]\s*36|12\s*[-–]\s*24)\s+meses\b(?:\s+conforme\s+serviço)?",
                  MANUFACTURER, text, flags=re.I)
    text = re.sub(r"\bGarantia\s*:\s*(?:12|24|6)\s+meses\b[^<\n\"]{0,100}", "Garantia: " + WARRANTY, text, flags=re.I)
    text = re.sub(r"\bGarantia\s*:\s*1\s+ano\s+em\s+m[ãa]o[-\s]de[-\s]obra\s*\+\s*materiais conforme fabricante",
                  "Garantia: " + WARRANTY, text, flags=re.I)
    text = re.sub(r"\b12\s+meses\s+em\s+todos\s+os\s+trabalhos\b", WARRANTY, text, flags=re.I)
    text = re.sub(r"\bGarantia\s+de\s+(?:6\s+meses|1\s+ano)\b(?:\s+em\s+m[ãa]o[-\s]de[-\s]obra)?",
                  MANUFACTURER, text, flags=re.I)
    text = re.sub(r"\*\*Garantia\*\*\s+de\s+\d+\s+(?:anos?|meses?)\s+mínimo\s+nos\s+trabalhos",
                  "**Garantia do fabricante nos equipamentos e peças**", text, flags=re.I)
    text = re.sub(r"\*\*Garantia:\*\*\s+(?:Mínimo\s+)?\d+\s+(?:anos?|meses?)",
                  "**Garantia do fabricante**", text, flags=re.I)
    text = re.sub(r"Verifique\s+garantia(\*{0,2})\s*\(mínimo\s+\d+\s+anos\)",
                  r"Verifique garantia do fabricante\1 (2 anos)", text, flags=re.I)
    text = re.sub(r"\bgarantia\s+(?:mínima\s+)?\d+\s+anos\b", MANUFACTURER, text, flags=re.I)
    text = re.sub(r"\bVerifique\s+garantia\s*\(mínimo\s+\d+\s+anos\)", "Verifique garantia do fabricante (2 anos)", text, flags=re.I)
    # Travail, service, instalação : pas de garantie commerciale Norte.
    text = re.sub(r"garantia\s+(?:de\s+)?m[ãa]o[-\s]de[-\s]obra", "garantia do fabricante nos equipamentos e peças", text, flags=re.I)
    def noun_guarantee(match):
        tail = text[match.end():match.end() + 50]
        if "?" in tail.split("<", 1)[0].split(".", 1)[0]:
            return match.group()
        return MANUFACTURER + " nos equipamentos e peças"
    text = re.sub(r"garantia\s+(?:do|no|na|nos|nas)?\s*(?:serviços?|trabalho(?:s)?|instala[çc][ãa]o|arranjos?)"
                  r"(?:\s+(?:realizados?|executados?))?", noun_guarantee, text, flags=re.I)
    text = re.sub(r"garantia\s+no\s+material\s+e\s+m[ãa]o[-\s]de[-\s]obra", noun_guarantee, text, flags=re.I)
    text = re.sub(r"garantia\s+sobre\s+(?:os\s+)?trabalhos\s+realizados", noun_guarantee, text, flags=re.I)
    text = re.sub(r"garantia\s+sobre\s+(?:os\s+)?trabalhos", noun_guarantee, text, flags=re.I)
    text = re.sub(r"oferecemos\s+garantia\s+do\s+fabricante\s+nos\s+equipamentos\s+e\s+peças\s+de\s+m[ãa]o\s+de\s+obra\s+e\s+garantia\s+do\s+fabricante\s+nos\s+materiais\s+fornecidos\s+por\s+nós",
                  WARRANTY, text, flags=re.I)
    text = re.sub(r"\bgarantia\s+(?:real|completa|extensa|incluída|incluida)\b", noun_guarantee, text, flags=re.I)
    text = re.sub(r"\bGarantia:\s*Trabalho profissional com garantia extensa",
                  "Garantia: " + WARRANTY, text, flags=re.I)
    # Étiquettes isolées : conserver les vrais liens de navigation /garantia.
    text = re.sub(r"(<h[1-6]\b[^>]*>\s*(?:[^<]{0,5}\s*)?)Garantia(\s*</h[1-6]>)",
                  lambda m: m.group(1) + "Garantia do fabricante" + m.group(2), text, flags=re.I)
    text = re.sub(r"Todos os trabalhos com garantia", WARRANTY, text, flags=re.I)
    text = re.sub(r"\s+com\s+garantia(?=\s*(?:<|\.|$))", "", text, flags=re.I)
    text = re.sub(r"Trabalho e garantia completa", "Trabalho profissional", text, flags=re.I)
    text = re.sub(r"Serviço profissional com garantia e equipamento certificado",
                  "Serviço profissional com equipamento certificado", text, flags=re.I)
    text = re.sub(r"\bserviço, profissional e transparente\b", "serviço profissional e transparente", text, flags=re.I)
    text = re.sub(r"\bmas a mesma garantia\b", "e as mesmas condições de prestação", text, flags=re.I)
    text = re.sub(r",\s*garantia\.", ", " + MANUFACTURER + " nos equipamentos e peças.", text, flags=re.I)
    # R145 : pas de promesse de réponse ni d'arrivée chiffrée.
    text = re.sub(r"garantimos\s+resposta\s+em\s+\d+(?:[.,]\d+)?\s*(?:minutos?|horas?)\.?", "", text, flags=re.I)
    text = replace_exact(text, "Garantimos conformidade total com as normas portuguesas.",
                         "Cumprimos as normas portuguesas aplicáveis.")
    text = re.sub(r"garantimos\s+trabalho\s+conforme\s+e\s+seguro", "Trabalho conforme e seguro", text, flags=re.I)
    text = re.sub(r"garantimos\s+atenção[^<\.\"\n]*", PHONE, text, flags=re.I)
    text = replace_exact(text, "garantida Atendimento mediante confirmação", ARRIVAL)
    text = re.sub(r"\bchegada garantida\b[^<\n\"]*", ARRIVAL, text, flags=re.I)
    text = re.sub(r"garantimos\s+segurança\s+e\s+qualidade", "priorizamos segurança e qualidade", text, flags=re.I)
    text = re.sub(r"resposta\s+rápida", "atendimento telefónico", text, flags=re.I)
    # Verbes / participes de promesse : synonymes PT-PT, pas de résultat garanti.
    text = re.sub(BAD_ROOT, lambda m: "assegur" if m.group().islower() else "Assegur", text, flags=re.I)
    text = re.sub(r"\bgarantir\b", "assegurar", text, flags=re.I)
    text = re.sub(r"\bgarantem\b", "asseguram", text, flags=re.I)
    text = re.sub(r"\bgarante\b", "assegura", text, flags=re.I)
    text = re.sub(r"\bgarantida\b", "assegurada", text, flags=re.I)
    text = re.sub(r"\bgarantido\b", "assegurado", text, flags=re.I)
    text = replace_exact(text, "Garantia de em mão de obra", "Garantia do fabricante nos equipamentos e peças")
    text = replace_exact(text, "garantia de sobre os trabalhos realizados", "garantia do fabricante nos equipamentos e peças")
    text = re.sub(r"garantia\s+(?:de\s+)?sobre\s+(?:os\s+)?trabalhos\s+realizados", "garantia do fabricante nos equipamentos e peças", text, flags=re.I)
    text = replace_exact(text, "Sim, garantia de em mão de obra e conforme fabricante em materiais.", "Sim. " + WARRANTY)
    text = replace_exact(text, "de garantia em mão de obra e instalações. Material com garantia do fabricante.", WARRANTY)
    text = replace_exact(text, "Garantia do fabricante nos equipamentos e peças para mão-de-obra, mais garantia dos materiais.",
                         "Nos equipamentos e peças aplica-se a garantia do fabricante.")
    text = re.sub(r"\bgarantia\s+de\s+qualidade\b", "garantia do fabricante nos equipamentos e peças", text, flags=re.I)
    text = replace_exact(text, "garantia do fabricante conforme serviço", MANUFACTURER)
    text = re.sub(r"garantia\s+do\s+fabricante\s+formal", "garantia do fabricante nos equipamentos e peças", text, flags=re.I)
    text = re.sub(r"garantia\s+do\s+fabricante\s+(?:no|em)\s+(?:todos\s+os\s+)?(?:trabalho(?:s)?|serviços?)", "garantia do fabricante nos equipamentos e peças", text, flags=re.I)
    # Règle 8 : listes anciennes harmonisées, aucune méthode acceptée retirée.
    text = replace_exact(text, "Sim. Aceitamos dinheiro, multibanco, MB Way e transferência bancária.",
                         "Sim. " + PAYMENT)
    text = replace_exact(text, "Aceitamos pagamento por multibanco, MB WAY, transferência bancária, e dinheiro. Pagamento apenas após conclusão do serviço e sua total satisfação. Fatura fornecida. Valores TTC, IVA incluído.",
                         PAYMENT + " Fatura com NIF. Valores TTC, IVA incluído.")
    text = replace_exact(text, "Aceitamos dinheiro, multibanco, transferência bancária, MB WAY e cheque. Para serviços superiores a 500€, podemos acordar pagamento faseado. Emitimos fatura-recibo com IVA à taxa legal.",
                         PAYMENT + " Fatura com NIF. Valores TTC, IVA incluído.")
    text = replace_exact(text, "Para intervenções acima de 200€, aceitamos pagamento em 2x sem juros (50% no início, 50% no final). Para projetos acima de 500€, podemos negociar planos de pagamento personalizados. Aceitamos multibanco, MB WAY, transferência e dinheiro.",
                         PAYMENT + " Fatura com NIF. Valores TTC, IVA incluído.")
    text = replace_exact(text, "Sim, para obras acima de €3.000 oferecemos planos de pagamento em 3-12 meses sem juros.",
                         "Pagamento em dinheiro, Multibanco, MB Way, transferência bancária ou cartão. Fatura com NIF.")
    # Capitalisation demandée, y compris paymentAccepted / meta / JSON-LD.
    text = re.sub(r"\bmultibanco\b", "Multibanco", text)
    text = re.sub(r"\bMB\s*WAY\b|\bMBWay\b", "MB Way", text, flags=re.I)
    text = replace_exact(text, "Pagamento em numerário, Multibanco, MB Way, transferência bancária e cartão de débito ou crédito.",
                         "Pagamento em dinheiro, Multibanco, MB Way, transferência bancária e cartão de débito ou crédito.")
    text = replace_exact(text, "Pagamento disponível em numerário, Multibanco e MB Way.",
                         "Pagamento em dinheiro, Multibanco, MB Way, transferência bancária ou cartão.")
    text = replace_exact(text, "Aceitamos referência Multibanco, MB Way, e numerário.",
                         "Aceitamos dinheiro, Multibanco, MB Way, transferência bancária e cartão.")
    text = replace_exact(text, "Aceitamos transferencia bancaria e numerario.",
                         "Aceitamos dinheiro, Multibanco, MB Way, transferência bancária e cartão.")
    text = replace_exact(text, "Para trabalhos de valor elevado, é possível pagamento faseado (sinal + final). Emitimos sempre fatura.",
                         PAYMENT + " Fatura com NIF.")
    text = replace_exact(text, "Sim, em trabalhos grandes aceitamos pagamento por fases (sinal, durante, final).", PAYMENT)
    text = replace_exact(text, "### Oferecem financiamento ou pagamento faseado?", "### Quais as formas de pagamento?")
    text = replace_exact(text, "Posso pagar em prestações?", "Quais as formas de pagamento?")
    text = replace_exact(text, "Aceitam pagamento faseado?", "Quais as formas de pagamento?")
    text = replace_exact(text, "É possível pagar em prestações uma instalação elétrica residencial?", "Quais as formas de pagamento de uma instalação elétrica residencial?")
    # PT-BR isolé, sans toucher aux noms propres ni aux liens.
    text = re.sub(r"\bvocês\b", "consigo", text, flags=re.I)
    text = re.sub(r"\bvocê\b", "consigo", text, flags=re.I)
    text = replace_exact(text, "Preços Fixos", "Preços publicados")
    text = replace_exact(text, "Preços **Fixos**", "Preços **publicados**")
    text = replace_exact(text, "acessórios", "acessórios")
    text = replace_exact(text, "registrada", "registada")
    text = replace_exact(text, "retornamos", "voltamos")
    text = replace_exact(text, "combinar um atendimento", "combinar uma visita")
    text = replace_exact(text, "contatar", "contactar")
    for sentence in (PAYMENT, WARRANTY, ARRIVAL):
        text = text.replace(sentence + ".", sentence)
    return text


class Parser(HTMLParser):
    """Contrôle syntaxique : HTMLParser sans exception et JSON-LD parsable."""
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.in_json = False
        self.json_buf = []
        self.json_blocks = 0
    def handle_starttag(self, tag, attrs):
        if tag == "script" and dict(attrs).get("type", "").lower() == "application/ld+json":
            self.in_json = True
            self.json_buf = []
    def handle_data(self, data):
        if self.in_json:
            self.json_buf.append(data)
    def handle_endtag(self, tag):
        if tag == "script" and self.in_json:
            json.loads("".join(self.json_buf))
            self.json_blocks += 1
            self.in_json = False


def inspect_html(text: str) -> int:
    parser = Parser()
    parser.feed(text)
    parser.close()
    if parser.in_json:
        raise ValueError("JSON-LD non fermé")
    return parser.json_blocks


def population() -> list[Path]:
    files = list((ROOT / "client/public").rglob("*.html"))
    excluded = {"_archive", "_audit", "admin", "paa", "_reports"}
    files = [p for p in files if not excluded.intersection(p.relative_to(ROOT).parts)]
    for directory, suffixes in (("client/src", {".tsx", ".ts", ".json", ".md"}),
                                ("content/blog", {".md"})):
        for p in (ROOT / directory).rglob("*"):
            if p.is_file() and p.suffix in suffixes and not excluded.intersection(p.relative_to(ROOT).parts):
                files.append(p)
    return sorted(set(files))


def payment_counts(text: str) -> list[int]:
    return [len(re.findall(pattern, text, flags=re.I)) for pattern in (
        r"\b(?:dinheiro|numerário|numerario)\b", r"\bMultibanco\b",
        r"\bMB\s*Way\b", r"\btransferência bancária\b", r"\bcartão\b")]


def source_errors(text: str) -> list[str]:
    # Mots interdits exacts : ne pas matcher les règles du script lui-même.
    errors = [word for word in BAD if (word in text if word == "Preços Fixos" else word.lower() in text.lower())]
    # Toute durée non attribuée et toute garantie propre au travail.
    for m in re.finditer(r"[^<>\n\"]{0,110}garantia[^<>\n\"]{0,160}", text, flags=re.I):
        snippet = m.group()
        if not re.search(r"\bperder\s+a\s+garantia\b", snippet, re.I) and re.search(r"\b\d+(?:-\d+)?\s*(?:anos?|meses?)\s+garantia|\bgarantia\s+(?:(?!do fabricante)[^.;<>]){0,24}\d+\s+(?:anos?|meses?)", snippet, re.I):
            errors.append("durée: " + snippet)
        guarantee = re.search(r"garantia", snippet, re.I)
        segment = snippet[guarantee.end():].split("<", 1)[0].split(".", 1)[0]
        if "?" not in segment and re.search(r"garantia\s+(?:[^.;<>]{0,15}\s+)?(?:m[ãa]o[-\s]de[-\s]obra|no\s+serviço|nos\s+trabalhos|sobre\s+os\s+trabalhos|do\s+serviço)", snippet, re.I):
            errors.append("service: " + snippet)
        if re.search(r"\bTrabalho executado com garantia\b", snippet, re.I):
            errors.append("travail: " + snippet)
    # Paiement : méthodes non confirmées et capitalisation.
    for snippet in re.findall(r"[^<>\n\"]{0,80}\b(?:cheque|prestações|pagamento faseado)\b[^<>\n\"]{0,180}", text, re.I):
        errors.append("paiement non confirmé: " + snippet)
    if re.search(r"\bmultibanco\b", text):
        errors.append("capitalisation Multibanco")
    return list(dict.fromkeys(errors))


def self_test() -> None:
    samples = {
        "Sim, 2 anos garantia e fatura com NIF. MB Way e cartão aceites.": "Sim, fatura com NIF. " + PAYMENT + " " + WARRANTY,
        "🛡️ Garantia 2 anos garantia": "🛡️ Garantia do fabricante",
        "Garantia de mão de obra": WARRANTY,
        "Trabalho executado com garantia.": "",
        "garantia por escrito": WRITTEN,
        "Garantimos conformidade total com as normas portuguesas.": "Cumprimos as normas portuguesas aplicáveis.",
        "garantimos atenção em Bragança": PHONE,
        "Pagamento: dinheiro, multibanco, MB Way, transferência bancária e cartão": "Pagamento: dinheiro, Multibanco, MB Way, transferência bancária e cartão",
        "Não fazemos garantiz nada": "Não fazemos assegur nada",
        "Garantia do fabricante nas peças": "Garantia do fabricante nas peças",
    }
    for old, expected in samples.items():
        assert transform(old) == expected, (old, transform(old), expected)
        assert not source_errors(transform(old)), transform(old)
        assert transform(transform(old)) == transform(old), old
    assert transform('{"paymentAccepted":"Dinheiro, multibanco, MB Way"}') == '{"paymentAccepted":"Dinheiro, Multibanco, MB Way"}'
    assert inspect_html('<meta content="Sim, 2 anos garantia"><script type="application/ld+json">{"text":"Sim, 2 anos garantia e fatura com NIF. MB Way e cartão aceites."}</script>') == 1
    for bad in ("garanti" + "z", "resposta rápida", "IVA isento", "Preços Fixos", "garantia por escrito"):
        assert bad in source_errors(bad), bad
    with tempfile.TemporaryDirectory(prefix="enr-garantia-tests-") as temp:
        p = Path(temp) / "a.html"
        original = "Sim, 2 anos garantia e fatura com NIF. MB Way e cartão aceites.\n"
        p.write_text(original, encoding="utf-8")
        changed = transform(original)
        p.write_text(changed, encoding="utf-8")
        assert p.read_text(encoding="utf-8") == changed
    print("SELF_TEST=OK idempotence=OK JSON-LD=OK meta=OK fichiers=OK")


class TagShape(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.shapes = []
    def handle_starttag(self, tag, attrs):
        self.shapes.append((tag, tuple(key for key, value in attrs)))
    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
    def handle_endtag(self, tag):
        self.shapes.append(("/" + tag, ()))


def tag_shapes(text: str):
    parser = TagShape()
    parser.feed(text)
    parser.close()
    return parser.shapes


def check_diff(before: str, after: str, html: bool = False, label: str = "") -> None:
    """Structure et attributs identiques ; seuls des littéraux factuels sont ajoutés."""
    allowed_add = {PAYMENT, WARRANTY, MANUFACTURER, WRITTEN, ARRIVAL, PHONE,
                   "Sim, fatura com NIF. ", "Garantia: ", "Garantia do fabricante",
                   "Cumprimos as normas portuguesas aplicáveis.", "Preços publicados",
                   "Multibanco", "MB Way", "fatura com NIF e garantia do fabricante",
                   "nos equipamentos e peças", "Verifique garantia do fabricante (2 anos)",
                   "Nos equipamentos e peças aplica-se a garantia do fabricante.",
                   "Sim. ", "Pagamento: ", "Trabalho conforme e seguro",
                   "atendimento telefónico", "Atendimento telefónico",
                   "Quais as formas de pagamento?", "Quais", "formas", "pagamento?",
                   "priorizamos segurança e qualidade", "Serviço profissional com equipamento certificado",
                   "equipamento certificado", "profissional", "e as mesmas condições de prestação",
                   "contactar", "combinar uma visita", "voltamos", "registada", "consigo",
                   "assegurar", "assegur", "Assegur", "asseguram", "assegura", "assegurada", "assegurado",
                   "Pagamento em dinheiro, Multibanco, MB Way, transferência bancária ou cartão.",
                   "Fatura com NIF. Valores TTC, IVA incluído.", "Fatura com NIF. "}
    if html:
        assert tag_shapes(before) == tag_shapes(after), "Balise ou attribut modifié"
    allowed_words = set(re.findall(r"\w+|[^\w\s]", " ".join(allowed_add), flags=re.UNICODE))
    allowed_words.update(".,;:—-")
    token_pattern = r"\w+|[^\w\s]"
    additions = Counter(re.findall(token_pattern, after, flags=re.UNICODE)) - Counter(re.findall(token_pattern, before, flags=re.UNICODE))
    unexpected = sorted(word for word in additions if word.casefold() not in {w.casefold() for w in allowed_words})
    assert not unexpected, label + " ajout hors source: " + repr(unexpected)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    modes = ap.add_mutually_exclusive_group()
    modes.add_argument("--check", action="store_true")
    modes.add_argument("--apply", action="store_true")
    modes.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return 0
    before_files = {}
    changed = []
    replacements = 0
    html_count = 0
    json_count = 0
    for p in population():
        before = p.read_text(encoding="utf-8", errors="surrogateescape")
        before_files[p] = before
        after = transform(before)
        if p.suffix == ".html":
            json_count += inspect_html(after)
            html_count += 1
        if before == after:
            continue
        payment_before, payment_after = payment_counts(before), payment_counts(after)
        assert all(after_count >= before_count for before_count, after_count in zip(payment_before, payment_after)), str(p.relative_to(ROOT)) + " méthode acceptée retirée " + repr((payment_before, payment_after))
        check_diff(before, after, html=p.suffix == ".html", label=str(p.relative_to(ROOT)))
        changed.append(p)
        replacements += sum(a != b for a, b in zip(before, after)) + abs(len(after) - len(before))
        if args.apply:
            p.write_text(after, encoding="utf-8", errors="surrogateescape")
    mode = "APPLY" if args.apply else "CHECK"
    print(f"{mode} population={len(before_files)} changed={len(changed)} replacement_chars={replacements} HTMLParser=OK JSONLD={json_count}")
    print("RETOUR_ARRIERE=git revert <commit> (worktree neuf depuis origin/main ; aucun merge)")
    errors = []
    for p in before_files:
        after = p.read_text(encoding="utf-8", errors="surrogateescape") if args.apply else transform(before_files[p])
        for issue in source_errors(after):
            errors.append(f"{p.relative_to(ROOT)}: {issue}")
    if errors:
        print("\n".join(errors))
        print(f"SOURCE_ERRORS={len(errors)}")
        return 2
    print("SOURCE_ERRORS=0 source=20-BUSINESS-FACTS.json@2026-12-26 warranty/payments+Doctrine R145")
    return 1 if changed and not args.apply else 0


if __name__ == "__main__":
    sys.exit(main())
