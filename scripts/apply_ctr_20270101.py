#!/usr/bin/env python3
"""Lot CTR 2027-01-01 — eletricista-norte-reparos : title + description + miroirs og/twitter (head seul).

Source : GSC 28 j, API URL Inspection (pages indexées), requêtes par page.
GO Filipe 2027-01-01 14:01 UTC : « fais les deux s'il te plaît ». GATES : GATES-ctr-20270101.md.
Usage : python3 scripts/apply_ctr_20270101.py [--apply]   (défaut : --check, exit 2 si erreur)
NEW = {chemin relatif au dépôt : (title | None, description | None)} ; None = champ inchangé.
"""
import html
import re
import sys
from pathlib import Path

MODE_APPLY = "--apply" in sys.argv
ROOT = Path(__file__).resolve().parent.parent
NEW = {'client/public/blog/como-ligar-interruptor-duplo.html': ['Como Ligar Interruptor Duplo: Esquema, Fios e 5 Passos', 'Interruptor duplo para 2 lâmpadas: esquema de ligação com fase em L, retornos L1 e L2, cabo de 1,5 mm², 5 passos seguros e erros comuns.'], 'client/public/blog/guia-cores-fios-eletricos.html': ['Cores dos Fios Elétricos em Portugal: Tabela Completa', 'Fase castanho ou preto, neutro azul, terra verde-amarelo: tabela de cores dos fios elétricos em Portugal, sistema antigo e como confirmar cada fio.'], 'client/public/blog/como-ligar-interruptor-simples.html': ['Como Ligar um Interruptor Simples: Esquema e 2 Fios', 'Esquema de ligação de interruptor simples com 2 fios: fase, retorno e lâmpada, passo a passo, erros comuns e quando chamar um eletricista.'], 'client/public/blog/luzes-piscam-em-casa-causas.html': ['Luz Piscando em Casa: O Que Pode Ser e Como Resolver', 'As luzes piscam? Lâmpada solta, LED incompatível, neutro partido ou sobrecarga: como identificar a causa e quando chamar um eletricista.'], 'client/public/blog/tomada-nao-funciona-causas-solucoes.html': ['Tomada Não Funciona: O Que Pode Ser e 3 Testes Simples', 'Sem corrente na tomada? Teste o aparelho, o quadro e o circuito em 3 passos, veja as causas mais comuns e quando chamar um eletricista.'], 'client/public/blog/como-ligar-interruptor-e-tomada.html': ['Como Ligar Interruptor e Tomada Juntos: Guia de Ligação', 'Ligar tomada e interruptor no mesmo espelho: quando é possível, que fios são precisos (fase, neutro e terra) e por que não deve improvisar.'], 'client/public/blog/tabela-preco-instalacao-eletrica-residencial.html': ['Tabela de Preço de Instalação Elétrica Residencial', 'O que pesa no preço de uma instalação elétrica: mão de obra à hora, material, quadro e tomadas. Como pedir um orçamento por escrito.'], 'client/public/blog/potencia-contratada-como-aumentar.html': ['Como Aumentar a Potência Contratada: 6 Sinais e Passos', 'Disjuntor geral salta sempre? Veja os 6 sinais de falta de potência, como pedir o aumento ao seu comercializador e quando chamar um eletricista.'], 'client/public/blog/quanto-custa-instalacao-eletrica-completa.html': ['Instalação Elétrica Completa: Quanto Custa e O Que Inclui', 'Instalação nova ou renovação: quadro, circuitos, tomadas e certificação. Os 3 fatores que pesam no preço e como pedir orçamento por escrito.'], 'client/public/blog/guia-falha-energia.html': ['Sem Eletricidade em Casa? Causas e O Que Fazer no Quadro', 'Ficou sem eletricidade? Veja como distinguir uma falha geral de uma falha só em casa, o que verificar no quadro e os cuidados de segurança.'], 'client/public/blog/quadro-eletrico-barulho-causa.html': ['Disjuntor Fazendo Barulho? 6 Causas e Quando É Perigoso', 'Quadro elétrico a zumbir, estalar ou fazer click? As 6 causas, os 4 sinais de perigo e quando deve chamar um eletricista para o diagnosticar.'], 'client/public/blog/fio-derretido-causas-perigos.html': ['Cheiro a Fio Queimado em Casa: Causas e O Que Fazer', 'Cheiro a fio queimado ou plástico derretido? Veja as causas prováveis, os primeiros passos de segurança e quando chamar um eletricista.'], 'client/public/blog/como-saber-se-tomada-tem-terra.html': ['Tomada Sem Terra? Como Verificar e Porque É Perigoso', 'Tomada sem terra? Veja os sinais visuais, como confirmar com um testador elétrico e por que é perigoso. Quando é preciso ligar à terra.'], 'client/public/blog/disjuntor-dispara-constantemente.html': ['Disjuntor Dispara Constantemente? 7 Causas e Como Resolver', 'Disjuntor salta? Sobrecarga, curto-circuito, humidade ou defeito do próprio disjuntor: veja as 7 causas e como encontrar a origem em casa.'], 'client/public/blog/como-instalar-estores-eletricos.html': ['Como Ligar e Instalar Estores Elétricos: Esquema em 4 Passos', 'Ligação elétrica de estores: cabos, motor e comando em 4 passos. Tipos de motor, automatismos e cuidados a ter antes de mexer no quadro.'], 'client/public/blog/aquecimento-cabos-eletricos.html': ['Cabo Elétrico a Aquecer: É Normal? 7 Causas e Soluções', 'Cabo quente? Sobrecarga, subdimensionamento, ligações soltas ou mau contacto são causas comuns. Veja as 7 causas, as 4 soluções e o que não fazer.'], 'client/public/blog/como-instalar-motor-portao-eletrico.html': ['Como Ligar Motor de Portão Elétrico: Esquema e Segurança', 'Motor de portão elétrico: ligação à energia em 5 passos, tipos de motor (braço, deslizante, enterrado) e a segurança obrigatória.'], 'client/public/blog/como-instalar-tomada-eletrica.html': ['Como Instalar Tomada Elétrica: Passo a Passo com 3 Fios', None]}
FORBID = ['\\bLigue\\b', '\\b932\\b', '\\b928\\b', '€', '\\d+\\s?%', 'você|tremula|cadê|banheiro|celular', 'resposta rápida|prioritária', 'garantia', 'fossa|wallbox|solar|Ridgid|FLIR|Fluke|ROLeak', '\\b20\\d\\d\\b', 'urgente|imediato|imediatamente|rápido|rápida', '24 ?h', 'Trás-os-Montes', 'DGEG|TRIESP']
META_KEYS = ("description", "og:title", "og:description", "twitter:title", "twitter:description")
T_MIN, T_MAX, D_MIN, D_MAX = 25, 60, 110, 155


def attr(tag, name):
    m = re.search(r'\b%s="([^"]*)"' % re.escape(name), tag)
    return html.unescape(m.group(1)) if m else None


def split_head(s):
    i = s.find("</head>")
    return (s[:i], s[i:]) if i > 0 else (None, None)


def patch(s, T, D):
    """Retourne (nouveau, erreurs, n_tags_modifiés)."""
    errs, n = [], 0
    head, rest = split_head(s)
    if head is None:
        return s, ["pas de </head>"], 0
    if head.count("<title>") != 1:
        return s, ["<title> count %d" % head.count("<title>")], 0
    if T is not None:
        head = re.sub(r"<title>.*?</title>", "<title>%s</title>" % html.escape(T, quote=False), head, count=1, flags=re.S)
        n += 1
    if D is not None:
        tags = re.findall(r"<meta\b[^>]*>", head)
        hit = 0
        for tag in tags:
            k = attr(tag, "name") or attr(tag, "property")
            if k in META_KEYS and (k == "description" or k.endswith("description")):
                if attr(tag, "content") is None:
                    errs.append("meta %s sans content" % k)
                    continue
                head = head.replace(tag, re.sub(r'\bcontent="[^"]*"', 'content="%s"' % html.escape(D, quote=True), tag, count=1), 1)
                hit += 1
        if hit == 0:
            head = re.sub(r"(</title>\s*)", r'\1<meta name="description" content="%s">\n  ' % html.escape(D, quote=True), head, count=1)
        n += hit
    if T is not None:
        for tag in re.findall(r"<meta\b[^>]*>", head):
            k = attr(tag, "name") or attr(tag, "property")
            if k in ("og:title", "twitter:title") and attr(tag, "content") is not None:
                head = head.replace(tag, re.sub(r'\bcontent="[^"]*"', 'content="%s"' % html.escape(T, quote=True), tag, count=1), 1)
                n += 1
    return head + rest, errs, n


def fingerprints(s):
    h1 = re.findall(r"<h1[^>]*>(.*?)</h1>", s, re.S)
    canon = re.findall(r'<link[^>]*rel="canonical"[^>]*>', s)
    ld = s.count("application/ld+json")
    ctas = len(re.findall(r'href="(?:tel:|https://wa\.me/)', s))
    return (h1, canon, ld, ctas)


errors, changed, rows = [], 0, []
seen_desc = {}
for rel, (T, Dc) in NEW.items():
    p = ROOT / rel
    if not p.is_file():
        errors.append("%s : fichier absent" % rel)
        continue
    old = p.read_text(encoding="utf-8")
    head, _ = split_head(old)
    cur_t = html.unescape(re.search(r"<title>(.*?)</title>", head, re.S).group(1))
    m = [t for t in re.findall(r"<meta\b[^>]*>", head) if (attr(t, "name") or attr(t, "property")) == "description"]
    cur_d = attr(m[0], "content") if m else None
    eff_d = Dc if Dc is not None else cur_d
    for label, txt in (("title", T), ("desc", Dc)):
        if txt is None:
            continue
        if label == "title" and not (T_MIN <= len(txt) <= T_MAX):
            errors.append("%s : title %d car." % (rel, len(txt)))
        if label == "desc" and not (D_MIN <= len(txt) <= D_MAX):
            errors.append("%s : desc %d car." % (rel, len(txt)))
        for f in FORBID:
            if re.search(f, txt, re.I):
                errors.append("%s : %s interdit « %s »" % (rel, label, f))
    if eff_d:
        seen_desc.setdefault(eff_d, []).append(rel)
    new, errs, n = patch(old, T, Dc)
    errors += ["%s : %s" % (rel, e) for e in errs]
    if fingerprints(new) != fingerprints(old):
        errors.append("%s : invariant touché (H1/canonical/JSON-LD/tel/WhatsApp)" % rel)
    if n == 0 and new == old:
        rows.append((rel, "inchangé", 0))
        continue
    if new != old:
        changed += 1
        rows.append((rel, "MODIFIE" if MODE_APPLY else "à modifier", n))
        if MODE_APPLY:
            p.write_text(new, encoding="utf-8")
for d, rels in seen_desc.items():
    if len(rels) > 1:
        errors.append("desc dupliquée : %s" % ", ".join(rels))
print("%s : %d page(s), %d changée(s), %d erreur(s)" % ("APPLY" if MODE_APPLY else "CHECK", len(NEW), changed, len(errors)))
for r in rows:
    print("  %-11s %-62s tags=%d" % (r[1], r[0], r[2]))
for e in errors:
    print("  ERREUR", e)
sys.exit(2 if errors else 0)
