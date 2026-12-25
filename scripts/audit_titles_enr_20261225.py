#!/usr/bin/env python3
"""Audit ENR source and built served surfaces, 2026-12-25.
Read-only deterministic JSON/TSV. First title/description = effective head tags.
Usage: python3 scripts/audit_titles_enr_20261225.py --out=/tmp/audit [--head=HEAD]
Scans every client/public HTML and dist/public HTML. Does not render React or
prove live production; those levels are explicitly reported as unverified.
"""
from __future__ import annotations
import argparse, hashlib, io, json, re, subprocess, tarfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATS = ['a_invalid', 'b_no_brand', 'c_title_long', 'd_meta_length', 'e_service_mismatch', 'f_h1']
HEART = {'macedo-de-cavaleiros', 'braganca', 'mirandela', 'chaves', 'vila-real'}
SERVICES = ['quadros-eletricos', 'tomadas-interruptores', 'iluminacao', 'avarias-urgentes']
AREA = ['macedo', 'braganca', 'mirandela', 'chaves', 'vila-real', 'miranda-douro', 'mogadouro', 'torre-moncorvo', 'freixo-espada-cinta', 'valpacos', 'alfandega-da-fe', 'vila-flor', 'carrazeda-ansiaes', 'carrazeda-de-ansiaes', 'vimioso', 'vinhais', 'montalegre', 'boticas', 'murca', 'alijo', 'sabrosa', 'vila-pouca-de-aguiar', 'ribeira-de-pena', 'mondim-de-basto', 'peso-da-regua', 'lamego', 'vila-nova-foz-coa', 'sernancelhe', 'penedono', 'sao-joao-da-pesqueira', 'tabuaco', 'armamar', 'santa-marta-de-penaguiao', 'mesao-frio']
META = re.compile(r'<meta(?=[\s/>])[^>]*>', re.I)
TITLE = re.compile(r'<title(?=[\s/>])[^>]*>(.*?)</title(?=[\s/>])[^>]*>', re.I | re.S)
H1 = re.compile(r'<h1(?=[\s/>])[^>]*>(.*?)</h1(?=[\s/>])[^>]*>', re.I | re.S)
TAG = re.compile(r'<[^>]+>')

def attr(tag: str, name: str):
    m = re.search(r'\b' + re.escape(name) + r'\s*=\s*["\']([^"\']*)["\']', tag, re.I)
    return m.group(1) if m else None

def text(x: str):
    return TAG.sub('', x).strip()

def parse_html(s: str, rel: str, population: str):
    titles = TITLE.findall(s)
    title = text(titles[0]) if titles else ''
    metas = META.findall(s)
    descs = [attr(t, 'content') or '' for t in metas if (attr(t, 'name') or '').lower() == 'description']
    desc = descs[0] if descs else ''
    robots = [attr(t, 'content') or '' for t in metas if (attr(t, 'name') or '').lower() == 'robots']
    noindex = any(re.search(r'\bnoindex\b', x, re.I) for x in robots)
    h1s = H1.findall(s)
    slug = rel.removesuffix('.html').removesuffix('/index')
    stem = Path(slug).name
    service = next((x for x in SERVICES if stem.startswith(x + '-')), None)
    city = stem[len(service)+1:] if service else next((x for x in sorted(AREA, key=len, reverse=True) if x in stem), 'autre')
    if stem.startswith('concelhos/'): city = stem.split('/')[-1]
    category = 'village' if service and city not in AREA else 'service_x_city' if service else 'city_core' if city in HEART else 'city_concelho' if city in AREA or stem.startswith(('concelhos/', 'distrito-')) else 'service_root' if stem in SERVICES or slug in SERVICES else 'blog' if slug.startswith('/blog') or slug.startswith('blog/') else 'home' if rel == 'index.html' else 'other'
    flags = []
    # Empty pre-rendered heads are invalid even when robots is noindex.
    if not titles or not title or re.search(r'\?\?|/strong>|\b(?:null|undefined)\b|sob\s+orçamento\s+por\s+escrito', title, re.I): flags.append('a_invalid')
    if not noindex and 'Norte Reparos' not in title: flags.append('b_no_brand')
    if title and len(title) > 65: flags.append('c_title_long')
    if len(desc) < 80 or len(desc) > 160: flags.append('d_meta_length')
    service_terms = {
        'quadros-eletricos': ('quadro', 'quadros'),
        'tomadas-interruptores': ('tomada', 'tomadas', 'interruptor', 'interruptores'),
        'iluminacao': ('iluminação', 'iluminacao', 'led'),
        'avarias-urgentes': ('avaria', 'avarias', 'avarias elétricas', 'reparação'),
    }
    if service and title and not any(term in title.lower() for term in service_terms[service] + ('eletricista', 'plumber', 'canalizador')): flags.append('e_service_mismatch')
    if len(h1s) != 1 or not text(h1s[0]): flags.append('f_h1')
    warnings = []
    if len(descs) > 1: warnings.append('meta_description_duplicates')
    if len(titles) > 1: warnings.append('title_duplicates')
    if not desc and noindex: warnings.append('noindex_meta_missing')
    return {'path': '/' + slug if rel != 'index.html' else '/', 'file': rel, 'population': population, 'category': category, 'city': city, 'service': service, 'indexable': not noindex, 'robots': robots, 'title': title, 'title_count': len(titles), 'title_length': len(title), 'description': desc, 'description_length': len(desc), 'description_count': len(descs), 'h1_count': len(h1s), 'h1': [text(x) for x in h1s], 'flags': flags, 'warnings': warnings}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--head', help='audit git HEAD source snapshot instead of working tree')
    args = ap.parse_args()
    out = Path(args.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    rows, files = [], []
    archive = None
    if args.head:
        archive = tarfile.open(fileobj=io.BytesIO(subprocess.check_output(['git', 'archive', args.head, 'client/public'], cwd=ROOT)), mode='r:')
    for pop, folder in [('public_snapshot', ROOT / 'client/public'), ('build_output', ROOT / 'dist/public')]:
        if not folder.exists() or (args.head and pop == 'build_output'):
            files.append({'population': pop, 'status': 'absent'})
            continue
        for p in sorted(folder.rglob('*.html')):
            rel = p.relative_to(folder).as_posix()
            raw = archive.extractfile(p.relative_to(ROOT).as_posix()).read() if archive else p.read_bytes()
            rows.append(parse_html(raw.decode('utf-8'), rel, pop))
            files.append({'population': pop, 'file': rel, 'sha256': hashlib.sha256(raw).hexdigest()})
    urls = []
    for p in sorted((ROOT / 'client/public').glob('sitemap*.xml')):
        raw = archive.extractfile(p.relative_to(ROOT).as_posix()).read().decode() if archive else p.read_text()
        urls.extend(re.findall(r'<loc>\s*([^<]+?)\s*</loc>', raw))
    source_files = sorted(p for p in list((ROOT / 'scripts').rglob('*')) + list((ROOT / 'client/src').rglob('*')) if p.is_file() and p.suffix in {'.py', '.tsx', '.ts', '.mjs', '.json'} and any(x in str(p).lower() for x in ['cityservice', 'servicehub', 'seo', 'prerender', 'vill', 'freg', 'city', 'snapshot', 'titles']))
    inventory = {'run_at': datetime.now(timezone.utc).isoformat(), 'base_head': subprocess.check_output(['git', 'rev-parse', args.head or 'HEAD'], cwd=ROOT, text=True).strip(), 'html_counts': dict(Counter(x['population'] for x in files if 'file' in x)), 'sitemap_locations': len(urls), 'source_candidates': [str(p.relative_to(ROOT)) for p in source_files]}
    groups = {}
    for pop in sorted({x['population'] for x in rows}):
        groups[pop] = {'pages': 0, 'indexable': 0, 'by_category': {}, 'by_flag_indexable': {}, 'warnings': {}}
        for r in [r for r in rows if r['population'] == pop]:
            g = groups[pop]
            g['pages'] += 1; g['indexable'] += int(r['indexable'])
            g['by_category'][r['category']] = g['by_category'].get(r['category'], 0) + 1
            for flag in r['flags']:
                if r['indexable']: g['by_flag_indexable'][flag] = g['by_flag_indexable'].get(flag, 0) + 1
            for w in r['warnings']: g['warnings'][w] = g['warnings'].get(w, 0) + 1
    result = {'summary': groups, 'inventory': inventory, 'population': files, 'pages': rows}
    for name, value in [('audit.json', result), ('inventory.json', inventory), ('population.json', files)]:
        (out / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    with (out / 'defects.tsv').open('w') as f:
        f.write('population\tindexable\tcategory\tpath\tflags\ttitle\tmeta_description\n')
        for r in rows:
            if r['flags']:
                f.write('\t'.join([r['population'], str(r['indexable']), r['category'], r['path'], ','.join(r['flags']), r['title'], r['description']]) + '\n')
    print(json.dumps(groups, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
