#!/usr/bin/env python3
"""Persistent ENR FAQPage generator, 2026-12-25.

HTML sources come from git archive HEAD, never React templates or a regenerated
normalizer. The committed audit population and explicit PT-PT editorial corpus
supply the 30 routes and their 6 question/answer pairs. Only head JSON-LD and a
visible details section are injected on targets without a valid FAQPage.
Every other byte of the source HTML, including noindex and existing schema, is
preserved. Usage:
  python3 scripts/enr_faqpage_jsonld_20261225.py --apply
  python3 scripts/enr_faqpage_jsonld_20261225.py --check
  python3 scripts/enr_faqpage_jsonld_20261225.py --check --audit-json=/absolute/audit.json
"""
from __future__ import annotations
import argparse
import html as htmllib
import io
import json
import re
import subprocess
import tarfile
from pathlib import Path
from urllib.parse import urlsplit

DOMAIN = 'https://eletricista-norte-reparos.pt'
MARKER = '20261225'
SCOPE_FILE = '_audit/2026-12-25-enr-faqpage/indexable-urls.txt'
DATA_FILE = '_audit/2026-12-25-enr-faqpage/faqs.json'
REPORT_FILE = '_audit/2026-12-25-enr-faqpage/report.json'
LD = re.compile(r'<script\b[^>]*type\s*=\s*["\']application/ld\+json["\'][^>]*>(.*?)</script\s*>', re.I | re.S)
HEAD_END = re.compile(r'</head\s*>', re.I)
TAG = re.compile(r'<[^>]+>')
META = re.compile(r'<meta(?=[\s/>])[^>]*>', re.I)
BANNED = re.compile(r'garantiz|resposta rápida|O ÚNICO|Preços Fixos|[\U0001F300-\U0001FAFF\u2600-\u27BF]', re.I)


def attr(tag, name):
    match = re.search(r'\b' + re.escape(name) + r'\s*=\s*["\']([^"\']*)["\']', tag, re.I)
    return match.group(1) if match else ''


def untext(value):
    return re.sub(r'\s+', ' ', htmllib.unescape(TAG.sub(' ', value))).strip()


def norm_route(value):
    value = urlsplit(value).path
    value = value.removeprefix('/client/public').removeprefix('client/public')
    value = value[:-len('index.html')] if value.endswith('index.html') else value.removesuffix('.html')
    return ('/' + value.lstrip('/')).rstrip('/') or '/'


def relative_for(route):
    local = route.strip('/')
    if local in {'', 'blog'}:
        raise ValueError('Les pages liste sans fichier propre sont hors population FAQ')
    return 'client/public/' + local + '.html'


def head_end(html):
    match = HEAD_END.search(html)
    if not match:
        raise ValueError('snapshot sans </head>')
    return match


def body_end(html):
    """Insert inside main, then before the final root div, never inside JS.

    Older minimal locality snapshots have no main/footer. Their first script is
    the global RGPD/CTA block after the root container has closed. Preferring
    that boundary to the final </body> makes the FAQ visible as a sibling.
    """
    body = html.lower().find('<body')
    start = html.lower().find('</head>') + len('</head>') if body < 0 else body
    for tag in ('</main>', '</footer>'):
        match = re.search(re.escape(tag), html[start:], re.I)
        if match:
            return start + match.start(), tag
    script = re.search(r'<script\b', html[start:], re.I)
    if script:
        end = start + script.start()
        closing = html.rfind('</div>', start, end)
        if closing >= 0:
            return closing, '</div> (root before global scripts)'
    comment = re.search(r'<!--\s*RGPD Bandeau UI\s*-->', html[start:], re.I)
    if comment:
        return start + comment.start(), 'RGPD banner boundary'
    match = re.search(r'</body\s*>', html[start:], re.I)
    if match:
        return start + match.start(), '</body>'
    raise ValueError('snapshot sans limite de contenu sûre')


def has_noindex(head):
    for tag in META.findall(head):
        name = attr(tag, 'name').lower()
        if name == 'robots' or attr(tag, 'http-equiv').lower() == 'x-robots-tag':
            if 'noindex' in attr(tag, 'content').lower():
                return True
    return False


def contains_faq(data):
    if isinstance(data, dict):
        return data.get('@type') == 'FAQPage' or any(contains_faq(value) for value in data.values())
    if isinstance(data, list):
        return any(contains_faq(value) for value in data)
    return False


def has_faqpage(html):
    end = head_end(html).start()
    for block in LD.findall(html[:end]):
        try:
            data = json.loads(block)
        except (ValueError, TypeError):
            # Preserve malformed schema; a declared FAQPage is not repaired or
            # duplicated by this focused lot. Avoid raw body script false hits.
            if 'FAQPage' in block:
                return True
            continue
        if contains_faq(data):
            return True
    return False


def load_editorial(root):
    data = json.loads((root / DATA_FILE).read_text(encoding='utf-8'))
    pages = data['pages']
    for route, category in pages.items():
        pairs = data[category]
        if not 4 <= len(pairs) <= 6:
            raise ValueError(f'Nombre de paires hors 4–6: {route}')
        for question, answer in pairs:
            if len(answer.split()) not in range(40, 81):
                raise ValueError(f'Réponse hors 40–80 mots: {route}')
            if BANNED.search(question + ' ' + answer):
                raise ValueError(f'Formulation interdite: {route}')
            if not question.endswith('?') or not answer.endswith('.'):
                raise ValueError(f'Question/réponse non déclarative: {route}')
    return {route: [tuple(pair) for pair in data[data['pages'][route]]]
            for route in pages}


ROOT = Path(__file__).resolve().parent.parent
FAQS = load_editorial(ROOT)


def scoped_routes(root):
    urls = [line.strip() for line in (root / SCOPE_FILE).read_text(encoding='utf-8').splitlines() if line.strip()]
    routes = [norm_route(url) for url in urls]
    if len(routes) != len(set(routes)):
        raise ValueError('Route en double dans le manifeste')
    if not routes or any(urlsplit(url).scheme != 'https' or urlsplit(url).netloc != 'eletricista-norte-reparos.pt' for url in urls):
        raise ValueError('Manifeste de population invalide')
    if set(routes) != set(FAQS):
        raise ValueError('Le manifeste et le corpus éditorial divergent')
    return routes


def core_routes(root):
    routes = set()
    for line in (root / 'scripts/core-urls-enr.txt').read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if line and not line.startswith('#'):
            routes.add(norm_route(line.removeprefix(DOMAIN)))
    return routes


def payload_for(url):
    pairs = FAQS[url]
    return {
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        'mainEntity': [{'@type': 'Question', 'name': question,
                        'acceptedAnswer': {'@type': 'Answer', 'text': answer}}
                       for question, answer in pairs],
    }


def validate_payload(data, url):
    if set(data) != {'@context', '@type', 'mainEntity'}:
        raise ValueError(f'Clés JSON-LD inattendues: {url}')
    if data['@context'] != 'https://schema.org' or data['@type'] != 'FAQPage':
        raise ValueError(f'Schéma FAQPage invalide: {url}')
    entities = data['mainEntity']
    if not 4 <= len(entities) <= 6 or len(entities) != len(FAQS[url]):
        raise ValueError(f'Population de questions invalide: {url}')
    for item, (question, answer) in zip(entities, FAQS[url]):
        if set(item) != {'@type', 'name', 'acceptedAnswer'} or item['@type'] != 'Question':
            raise ValueError(f'Question invalide: {url}')
        if set(item['acceptedAnswer']) != {'@type', 'text'} or item['acceptedAnswer']['@type'] != 'Answer':
            raise ValueError(f'Réponse invalide: {url}')
        if item['name'] != question or item['acceptedAnswer']['text'] != answer:
            raise ValueError(f'Parité éditoriale invalide: {url}')
        if not 40 <= len(answer.split()) <= 80 or BANNED.search(question + ' ' + answer):
            raise ValueError(f'Contenu FAQ invalide: {url}')


def injection_blocks(url):
    payload = payload_for(url)
    validate_payload(payload, url)
    head = ('<script data-enr-faq-jsonld="' + MARKER + '" type="application/ld+json">\n'
            + json.dumps(payload, ensure_ascii=False, indent=2) + '\n</script>\n')
    visible = ('<section id="perguntas-frequentes-enr" data-enr-faq="' + MARKER + '">\n'
               '<h2>Perguntas Frequentes</h2>\n'
               + ''.join('<details><summary><strong>' + question + '</strong></summary>\n<p>' + answer + '</p>\n</details>\n'
                         for question, answer in FAQS[url])
               + '</section>\n')
    return head, visible


def inject(html, url):
    if url not in FAQS:
        raise KeyError(f'Route hors corpus FAQ: {url}')
    if has_noindex(html[:head_end(html).start()]):
        raise ValueError(f'noindex interdit dans la population FAQ: {url}')
    if has_faqpage(html):
        return html
    start = head_end(html).start()
    end = body_end(html)[0]
    head, visible = injection_blocks(url)
    return html[:start] + head + html[start:end] + visible + html[end:]


def without_injection(html, url):
    """Recover the exact pre-injection source after this lot is committed."""
    if not has_faqpage(html):
        return html
    head, visible = injection_blocks(url)
    if html.count(head) != 1 or html.count(visible) != 1:
        raise ValueError(f'FAQPage préexistant inconnu, aucune réécriture: {url}')
    return html.replace(head, '', 1).replace(visible, '', 1)


def validate_injection(original, current, url):
    start = head_end(original).start()
    end = body_end(original)[0]
    head, visible = injection_blocks(url)
    expected = original[:start] + head + original[start:end] + visible + original[end:]
    if current != expected:
        raise ValueError(f'Octets hors FAQ modifiés: {url}')
    validate_rendered(current, url)


def validate_rendered(current, url):
    """Build may change declared asset hashes; its FAQ Q/R must stay exact."""
    visible_matches = re.findall(r'<section\b[^>]*data-enr-faq=["\']' + MARKER + r'["\'][^>]*>(.*?)</section\s*>', current, re.I | re.S)
    if len(visible_matches) != 1:
        raise ValueError(f'Section FAQ absente ou dupliquée: {url}')
    pairs = re.findall(r'<summary><strong>(.*?)</strong></summary>\s*<p>(.*?)</p>', visible_matches[0], re.S)
    data = json.loads(re.search(r'<script\b[^>]*data-enr-faq-jsonld=["\']' + MARKER + r'["\'][^>]*>(.*?)</script\s*>', current, re.S).group(1))
    validate_payload(data, url)
    expected_pairs = [(question, htmllib.escape(answer, quote=False)) for question, answer in FAQS[url]]
    if pairs != expected_pairs or len(pairs) != len(data['mainEntity']):
        raise ValueError(f'Parité JSON/HTML invalide: {url}')


def source_snapshots(root):
    archive = tarfile.open(fileobj=io.BytesIO(subprocess.check_output(
        ['git', 'archive', 'HEAD', 'client/public'], cwd=root)), mode='r:')
    with archive:
        return {member.name: archive.extractfile(member).read().decode('utf-8')
                for member in archive.getmembers()
                if member.isfile() and member.name.endswith('.html')}


def validate_dist(root, scope, originals):
    directory = root / 'dist/public'
    if not directory.exists():
        return {'available': False}
    report = {'available': True, 'targets': 0, 'valid_faqpage': 0, 'qr_identical': 0,
              'core_routes': len(core_routes(root)), 'core_html_served': 0, 'core_with_faqpage': 0}
    for route in sorted(scope):
        page = directory / relative_for(route).removeprefix('client/public/')
        current = page.read_text(encoding='utf-8')
        if has_noindex(current[:head_end(current).start()]):
            raise ValueError(f'noindex apparu dans le build: {route}')
        if not has_faqpage(current):
            raise ValueError(f'FAQPage absent du build: {route}')
        validate_rendered(current, route)
        report['targets'] += 1
        report['valid_faqpage'] += 1
        report['qr_identical'] += 1
    for route in sorted(core_routes(root)):
        local = 'index.html' if route == '/' else 'blog/index.html' if route == '/blog' else route.strip('/') + '.html'
        path = directory / local
        if not path.exists():
            raise ValueError(f'Route core non servie: {route}')
        current = path.read_text(encoding='utf-8')
        if has_noindex(current[:head_end(current).start()]):
            raise ValueError(f'Core noindex inattendu: {route}')
        report['core_html_served'] += 1
        if has_faqpage(current):
            report['core_with_faqpage'] += 1
    if report['core_routes'] != 620 or report['core_html_served'] != 620:
        raise ValueError('Invariant core 620/620 HTML servis rompu')
    return report


def validate_audit_population(path, root):
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    urls = data['ENR']
    routes = [norm_route(url) for url in urls]
    if len(urls) != 30 or set(routes) != set(scoped_routes(root)):
        raise ValueError('Le rapport d’audit ENR et le manifeste divergent')
    if any(urlsplit(url).scheme != 'https' or urlsplit(url).netloc != 'eletricista-norte-reparos.pt' for url in urls):
        raise ValueError('URL d’audit invalide')
    return {'source': str(Path(path).resolve()), 'ENR_gaps_before': len(urls),
            'audit_population_exact': True, 'audit_all_residual_after_projected': 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--apply', action='store_true')
    group.add_argument('--check', action='store_true')
    parser.add_argument('--root', default=str(ROOT))
    parser.add_argument('--audit-json')
    parser.add_argument('--no-report-write', action='store_true')
    args = parser.parse_args()
    root = Path(args.root).resolve()
    scope = scoped_routes(root)
    if not set(scope) <= core_routes(root):
        raise ValueError('Cible hors population core')
    originals = source_snapshots(root)
    targets = {relative_for(route): route for route in scope}
    for relative, route in targets.items():
        if relative not in originals:
            raise ValueError(f'Snapshot introuvable dans HEAD: {relative}')
        if has_noindex(originals[relative][:head_end(originals[relative]).start()]):
            raise ValueError(f'noindex interdit: {route}')
    initial_missing = [route for relative, route in targets.items() if not has_faqpage(originals[relative])]
    changed, written, residual = [], [], []
    for relative, route in sorted(targets.items()):
        original = without_injection(originals[relative], route)
        new = inject(original, route)
        validate_injection(original, new, route) if new != original else None
        path = root / relative
        before = path.read_bytes().decode('utf-8')
        validate_injection(original, before, route)
        if before != new:
            changed.append(relative)
            if args.apply:
                path.write_bytes(new.encode('utf-8'))
                written.append(relative)
        current = new if args.apply else before
        if not has_faqpage(current):
            residual.append(route)
    for relative, original in sorted(originals.items()):
        if relative not in targets and (root / relative).read_bytes().decode('utf-8') != original:
            raise ValueError(f'Snapshot hors périmètre modifié: {relative}')
    if residual:
        raise ValueError(f'Résiduels après application: {residual}')
    report = {
        'mode': 'archive_head_apply' if args.apply else 'archive_head_check',
        'marker': MARKER,
        'target_count': len(scope),
        'qa_pairs': sum(len(FAQS[route]) for route in scope),
        'min_words_per_answer': min(len(answer.split()) for route in scope for question, answer in FAQS[route]),
        'max_words_per_answer': max(len(answer.split()) for route in scope for question, answer in FAQS[route]),
        'source_faqpage_before': sum(has_faqpage(html) for html in originals.values() if HEAD_END.search(html)),
        'source_missing_before': len(initial_missing),
        'source_faqpage_after_projected': sum(has_faqpage(html) for html in originals.values() if HEAD_END.search(html)) + len(initial_missing),
        'targets_valid_after': len(scope) - len(residual),
        'residual_in_scope_after': len(residual),
        'json_parse_ok': True,
        'qr_identical_ok': True,
        'outside_faq_invariants_ok': True,
        'non_target_html_unchanged': len(originals) - len(targets),
        'noindex_unchanged': True,
        'changed': len(changed),
        'written': len(written),
        'check': args.check,
        'changed_files': changed,
        'written_files': written,
        'targets': [DOMAIN + route for route in scope],
    }
    if args.audit_json:
        report['audit'] = validate_audit_population(args.audit_json, root)
    report['build'] = validate_dist(root, scope, originals)
    report_path = root / REPORT_FILE
    serialized = json.dumps(report, ensure_ascii=False, indent=2) + '\n'
    if not args.no_report_write and (not report_path.exists() or report_path.read_text(encoding='utf-8') != serialized):
        report_path.write_text(serialized, encoding='utf-8')
    print(json.dumps({key: report[key] for key in ('target_count', 'qa_pairs', 'source_missing_before',
                                                  'targets_valid_after', 'residual_in_scope_after', 'changed',
                                                  'written', 'check')}, ensure_ascii=False))
    if args.check and changed:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
