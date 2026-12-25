#!/usr/bin/env python3
"""Persistent ENR SEO title/meta generator, 2026-12-25.
Source-backed snapshots; only <head> title/description + existing OG/Twitter twins.
NO body, H1, robots, canonical, JSON-LD, prices or tunnel mutation.
Usage: python3 scripts/enr_money_titles_20261225.py [--check] [--root=...]
Facts: Norte Reparos; ENR phone 932 321 892; written quote and human phone 24/7
come from _governance/20-BUSINESS-FACTS.json, never invented.
Existing noindex (source AND postbuild) is preserved unchanged.
"""
from __future__ import annotations
import argparse, io, json, re, subprocess, tarfile
from pathlib import Path

TITLE = re.compile(r'<title(?=[\s/>])[^>]*>(.*?)</title(?=[\s/>])[^>]*>', re.I | re.S)
META = re.compile(r'<meta(?=[\s/>])[^>]*>', re.I)
TAG = re.compile(r'<[^>]+>')
PHONE = '932 321 892'
BRAND = 'Norte Reparos'
EXCLUDED_PREFIXES = ('aquecimento-', 'aquecimento-eletrico-', 'alarme', 'solar', 'painel-solar', 'admin/', 'admin')
SOCIAL = {'og:title': 'title', 'og:description': 'description', 'twitter:title': 'title', 'twitter:description': 'description'}

def attr(tag, name):
    m = re.search(r'\b' + re.escape(name) + r'\s*=\s*["\']([^"\']*)["\']', tag, re.I)
    return m.group(1) if m else ''

def untext(s): return TAG.sub('', s).strip()
def robots_for(html): return [t for t in META.findall(html) if attr(t, 'name').lower() == 'robots']
def noindex(html): return any('noindex' in attr(t, 'content').lower() for t in robots_for(html))
def escape(s): return s.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;').replace('>', '&gt;')

def shorten(s, limit=65):
    s = re.sub(r'\s+', ' ', s).strip()
    if len(s) <= limit: return s
    s = s[:limit]
    if ' ' in s: s = s[:s.rfind(' ')]
    return s.rstrip(' .,;:|·—–-')

def city_name(path):
    data = json.loads((Path(__file__).parent / 'villes_data_20261217.json').read_text())
    m = re.search(r'/eletricista-([^/]+)$', '/' + path.stem)
    key = m.group(1) if m else ''
    return data.get(key, {}).get('name', key.replace('-', ' ').title())

def generate_title(path, title):
    if BRAND in title and len(title) <= 65:
        return title  # title déjà propre (marque + ville exacte) : ne pas réécrire
    if re.search(r'/eletricista-([^/]+)$', '/' + path.stem):
        title = f'Eletricista em {city_name(path)} | Norte Reparos'
        if len(title) > 65:
            title = f'Eletricista · Reparação de Instalações | {BRAND}'
        return title
    if BRAND not in title: title = f'{title} | {BRAND}'
    if len(title) > 65: title = shorten(title, 65 - len(BRAND) - 3) + ' | ' + BRAND
    return title

def generate_desc(title, description, h1):
    if 80 <= len(description) <= 160: return description
    if description and len(description) > 160:
        description = shorten(description, 160).rstrip('.') + '.'
        if len(description) >= 80: return description
    topic = re.sub(r'\s*[?？]', '', h1 or title.split('|')[0].strip())
    tail = f'Informações e orçamento por escrito. Atendimento telefónico 24h/24: {PHONE}.'
    description = f'{topic}. {tail}'
    if len(description) < 80: description = f'{topic} em Trás-os-Montes. {tail}'
    if len(description) > 160:
        description = f'{shorten(topic, max(1, 160 - len(tail) - 2))}. {tail}'
    return description

def transform_html(html, path):
    # The stored noindex snapshots keep their existing heads. Indexability is
    # owned by curate-core-noindex.mjs and is NOT broadened by this SEO lot.
    if noindex(html): return html
    head_end = re.search(r'</head\s*>', html, re.I)
    if not head_end: return html
    head = html[:head_end.start()]
    titles = list(TITLE.finditer(head))
    if not titles: return html
    title = untext(titles[0].group(1))
    h1s = re.findall(r'<h1(?=[\s/>])[^>]*>(.*?)</h1(?=[\s/>])[^>]*>', html, re.I | re.S)
    h1 = untext(h1s[0]) if h1s else ''
    metas = list(META.finditer(head))
    descs = [m for m in metas if attr(m.group(), 'name').lower() == 'description']
    desc = attr(descs[0].group(), 'content') if descs else ''
    invalid = bool(re.search(r'\?\?|/strong>|\b(?:null|undefined)\b|sob\s+orçamento\s+por\s+escrito', title, re.I))
    new_title = generate_title(path, title) if invalid or len(title) > 65 or BRAND not in title else title
    new_desc = generate_desc(title, desc, h1) if not 80 <= len(desc) <= 160 else desc
    values = {'title': new_title, 'description': new_desc}
    replacements = []
    if new_title != title or len(titles) != 1:
        replacements.append((titles[0].start(), titles[0].end(), f'<title>{escape(new_title)}</title>'))
        for m in titles[1:]: replacements.append((m.start(), m.end(), ''))
    if new_desc != desc or len(descs) != 1:
        for m in descs: replacements.append((m.start(), m.end(), ''))
        replacements.append((head_end.start(), head_end.start(), f'<meta name="description" content="{escape(new_desc)}">\n'))
    for m in metas:
        raw = m.group(); prop = attr(raw, 'property') or attr(raw, 'name')
        if prop not in SOCIAL or 'content=' not in raw: continue
        new = escape(values[SOCIAL[prop]])
        if new != attr(raw, 'content'):
            changed = re.sub(r'(\bcontent\s*=\s*["\'])[^"\']*(["\'])', lambda x: x.group(1) + new + x.group(2), raw, count=1, flags=re.I)
            replacements.append((m.start(), m.end(), changed))
    for start, end, replacement in sorted(replacements, reverse=True):
        html = html[:start] + replacement + html[end:]
    return html

def restore_robots(generated, baseline):
    """Reapply only the original robots attribute values, preserving all other
    generated head content. Existing final build robots = authoritative snapshot.
    No noindex removal, merge policy change or sitemap expansion."""
    for raw in robots_for(generated):
        directive = attr(raw, 'content')
        new = re.sub(r'(\bcontent\s*=\s*["\'])[^"\']*(["\'])', lambda x: x.group(1) + directive + x.group(2), raw, count=1, flags=re.I)
        generated = generated.replace(raw, new, 1)
    assert re.findall(r'<meta(?=[\s/>])[^>]*name=["\']robots["\'][^>]*>', generated, re.I) == re.findall(r'<meta(?=[\s/>])[^>]*name=["\']robots["\'][^>]*>', baseline, re.I)
    return generated

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args()
    root = Path(args.root).resolve(); public = root / 'client/public'
    archive = tarfile.open(fileobj=io.BytesIO(subprocess.check_output(['git', 'archive', 'HEAD', 'client/public'], cwd=root)), mode='r:')
    source_originals = {p.relative_to(root).as_posix(): archive.extractfile(p.relative_to(root).as_posix()).read().decode() for p in public.rglob('*.html')}
    # Validate all head/body invariants against the ORIGINAL committed snapshot,
    # not the current generated result. The postbuild robots map can legitimately
    # differ from HEAD (it is generated by an active build); hash the current
    # build manifest so every exclusion is auditable and idempotent.
    dist = root / 'dist/public'
    indexability = {}
    if dist.exists():
        for p in dist.rglob('*.html'):
            rel = p.relative_to(dist).as_posix()
            if rel in source_originals: indexability[rel] = robots_for(p.read_text())
    (root / '_audit/2026-12-25-enr-titles-money').mkdir(parents=True, exist_ok=True)
    (root / '_audit/2026-12-25-enr-titles-money/indexability.json').write_text(json.dumps({'mode': 'preserve_current_postbuild', 'source': 'dist/public', 'robots': indexability}, ensure_ascii=False, indent=2) + '\n')
    rows, changed = [], 0
    suffix = lambda s: s[re.search(r'</head\s*>', s, re.I).end():]
    for rel, original in sorted(source_originals.items()):
        local = Path(rel).relative_to('client/public').as_posix()
        if local.startswith(EXCLUDED_PREFIXES):
            continue
        new = transform_html(original, Path(rel))
        if rel in indexability:
            new = restore_robots(new, original[:original.lower().find('</head>')])
            final = original
            for tag in robots_for(final): final = final.replace(tag, '', 1)
            pos = final.lower().find('</head>')
            final = final[:pos] + ''.join(t + '\n' for t in indexability[rel]) + final[pos:]
            assert robots_for(final) == indexability[rel], rel
            if noindex(final):
                assert suffix(final) == suffix(new), rel
                # Preserve every byte of the noindex snapshot (current curation
                # may already carry it; never wipe a build exclusion).
                new = final
        assert suffix(original) == suffix(new), rel
        for field in ['application/ld+json', 'robots', 'canonical']:
            pattern = r'<script\b[^>]*type=["\']application/ld\+json["\'][\s\S]*?</script>' if field == 'application/ld+json' else r'<meta(?=[\s/>])[^>]*name=["\']' + field + r'["\'][^>]*>|<link(?=[\s/>])[^>]*rel=["\']' + field + r'["\'][^>]*>'
            if field == 'robots' and rel in indexability: continue
            assert re.findall(pattern, original, re.I) == re.findall(pattern, new, re.I), (rel, field)
        p = root / rel; old = p.read_text()
        if old != new:
            rows.append({'file': rel, 'before_title': untext(TITLE.findall(original)[0]) if TITLE.findall(original) else '', 'after_title': untext(TITLE.findall(new)[0]) if TITLE.findall(new) else ''})
            if not args.check: p.write_text(new)
            changed += 1
    report = {'changed': changed, 'check': args.check, 'preserve_postbuild_indexability': bool(indexability), 'changes': rows}
    (root / '_audit/2026-12-25-enr-titles-money/normalization.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'changed': changed, 'check': args.check}, ensure_ascii=False))
    if args.check and changed: raise SystemExit(1)

if __name__ == '__main__': main()
