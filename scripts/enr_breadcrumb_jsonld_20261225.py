#!/usr/bin/env python3
"""Persistent ENR BreadcrumbList generator, 2026-12-25.

Reads snapshots from git archive HEAD, never regenerates them from templates.
Only injects one JSON-LD script immediately before </head> on indexable core
pages without an existing BreadcrumbList in their head. H1/title names and URL
paths are existing sources; no locality, offer or business fact is invented.
Robots, canonical, sitemap, generators, body, H1, title and meta are preserved.
Usage: python3 scripts/enr_breadcrumb_jsonld_20261225.py [--check] [--root=...]
       [--audit-json=/absolute/path/to/audit.json]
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
from urllib.parse import quote, unquote, urlsplit

DOMAIN = 'https://eletricista-norte-reparos.pt'
BRAND = 'Norte Reparos'
MARKER = '20261225'
SCOPE_FILE = '_audit/2026-12-25-enr-breadcrumb/indexable-urls.txt'
EXCLUDED_PREFIXES = ('aquecimento-', 'aquecimento-eletrico-', 'alarme', 'solar', 'painel-solar', 'admin/', 'admin')
TITLE = re.compile(r'<title(?=[\s/>])[^>]*>(.*?)</title(?=[\s/>])[^>]*>', re.I | re.S)
H1 = re.compile(r'<h1(?=[\s/>])[^>]*>(.*?)</h1(?=[\s/>])[^>]*>', re.I | re.S)
META = re.compile(r'<meta(?=[\s/>])[^>]*>', re.I)
LD = re.compile(r'<script\b[^>]*type\s*=\s*["\']application/ld\+json["\'][^>]*>(.*?)</script\s*>', re.I | re.S)
MARKED_LD = re.compile(r'<script\b[^>]*data-enr-breadcrumb-jsonld=["\']' + MARKER + r'["\'][^>]*>(.*?)</script\s*>', re.I | re.S)
HEAD_END = re.compile(r'</head\s*>', re.I)
TAG = re.compile(r'<[^>]+>')


def attr(tag, name):
    match = re.search(r'\b' + re.escape(name) + r'\s*=\s*["\']([^"\']*)["\']', tag, re.I)
    return match.group(1) if match else ''


def untext(value):
    return re.sub(r'\s+', ' ', htmllib.unescape(TAG.sub(' ', value))).strip()


def head_end(html):
    match = HEAD_END.search(html)
    if not match:
        raise ValueError('snapshot sans </head>')
    return match


def has_noindex(head):
    return any(attr(tag, 'name').lower() == 'robots' and 'noindex' in attr(tag, 'content').lower()
               for tag in META.findall(head))


def has_breadcrumb(head):
    for block in LD.findall(head):
        try:
            data = json.loads(block)
        except (ValueError, TypeError):
            # Malformed pre-existing schema is not repaired by this lot, but
            # its declared BreadcrumbList must still prevent a duplicate block.
            if 'BreadcrumbList' in block:
                return True
            continue
        if contains_breadcrumb(data):
            return True
    return 'BreadcrumbList' in re.sub(r'<script\b[\s\S]*?</script\s*>', '', head, flags=re.I)


def contains_breadcrumb(data):
    if isinstance(data, dict):
        return data.get('@type') == 'BreadcrumbList' or any(contains_breadcrumb(value) for value in data.values())
    if isinstance(data, list):
        return any(contains_breadcrumb(value) for value in data)
    return False


def norm_route(value):
    value = urlsplit(value).path
    if value == 'index.html' or value.endswith('/index.html'):
        value = value[:-len('index.html')]
    else:
        value = value.removesuffix('.html')
    if not value.startswith('/'):
        value = '/' + value
    value = value.rstrip('/') or '/'
    return value


def url_for(relative):
    local = relative.removeprefix('client/public/')
    if local == 'index.html':
        path = '/'
    elif local.endswith('/index.html'):
        path = '/' + local[:-len('index.html')]
    else:
        path = '/' + local.removesuffix('.html')
    return DOMAIN + quote(unquote(path), safe='/%._~-')


def page_name(html):
    h1s = H1.findall(html)
    name = untext(h1s[0]) if h1s else ''
    if not name:
        titles = TITLE.findall(html)
        name = untext(titles[0]) if titles else ''
        name = re.sub(r'\s*\|\s*' + re.escape(BRAND) + r'\s*$', '', name, flags=re.I)
    if not name:
        raise ValueError('ni H1 ni title exploitable')
    return name


def payload_for(relative, html):
    url = url_for(relative)
    items = [{'@type': 'ListItem', 'position': 1, 'name': 'Início', 'item': DOMAIN + '/'}]
    parts = url.removeprefix(DOMAIN).strip('/').split('/')
    # Only a real known directory is added. A multi-segment slug does not
    # authorize an invented city/service hierarchy or a parent page.
    if len(parts) > 1 and parts[0] == 'blog':
        items.append({'@type': 'ListItem', 'position': 2, 'name': 'Blog', 'item': DOMAIN + '/blog/'})
    items.append({'@type': 'ListItem', 'position': len(items) + 1, 'name': page_name(html), 'item': url})
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': items}


def validate_payload(data, relative, html):
    assert data['@context'] == 'https://schema.org', relative
    assert data['@type'] == 'BreadcrumbList', relative
    items = data['itemListElement']
    url = url_for(relative)
    assert len(items) in (2, 3), relative
    assert [item['position'] for item in items] == list(range(1, len(items) + 1)), relative
    for item in items:
        assert item['@type'] == 'ListItem', relative
        assert isinstance(item['name'], str) and item['name'].strip(), relative
        assert isinstance(item['item'], str), relative
        parsed = urlsplit(item['item'])
        assert parsed.scheme == 'https' and parsed.netloc == 'eletricista-norte-reparos.pt', relative
        assert not parsed.query and not parsed.fragment, relative
    assert items[0] == {'@type': 'ListItem', 'position': 1, 'name': 'Início', 'item': DOMAIN + '/'}, relative
    if len(items) == 3:
        assert items[1] == {'@type': 'ListItem', 'position': 2, 'name': 'Blog', 'item': DOMAIN + '/blog/'}, relative
    assert items[-1]['name'] == page_name(html), relative
    assert items[-1]['item'] == url, relative


def inject(html, relative):
    payload = payload_for(relative, html)
    validate_payload(payload, relative, html)
    block = ('<script data-enr-breadcrumb-jsonld="' + MARKER + '" type="application/ld+json">\n'
             + json.dumps(payload, ensure_ascii=False, indent=2) + '\n</script>\n')
    end = head_end(html).start()
    return html[:end] + block + html[end:]


def source_snapshots(root):
    archive = tarfile.open(fileobj=io.BytesIO(subprocess.check_output(
        ['git', 'archive', 'HEAD', 'client/public'], cwd=root)), mode='r:')
    with archive:
        return {member.name: archive.extractfile(member).read().decode('utf-8')
                for member in archive.getmembers()
                if member.isfile() and member.name.endswith('.html')}


def core_routes(root):
    routes = {'/', '/blog'}
    for line in (root / 'scripts/core-urls-enr.txt').read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if line and not line.startswith('#'):
            routes.add(norm_route(line.removeprefix(DOMAIN)))
    return routes


def scoped_routes(path):
    urls = [line.strip() for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]
    routes = {norm_route(url) for url in urls}
    assert routes, path
    assert all(urlsplit(url).netloc == 'eletricista-norte-reparos.pt' for url in urls), path
    return routes


def validate_injection(original, current, relative):
    matches = list(MARKED_LD.finditer(current))
    assert len(matches) == 1, relative
    end = head_end(original).start()
    assert current[:matches[0].start()] == original[:end], relative
    assert current[matches[0].start():] == matches[0].group(0) + '\n' + original[end:], relative
    assert current.endswith(original[end:]), relative
    assert current[:end].count('data-enr-breadcrumb-jsonld="' + MARKER + '"') == 0, relative
    data = json.loads(matches[0].group(1))
    validate_payload(data, relative, current)


def audit_counts(path, files):
    """Read-only comparison with the production snapshot, never rewrites it."""
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    rows = [row for row in data['ENR_pages'] if not row['noindex']]
    def counts():
        found, missing, unmapped = [], [], []
        for row in rows:
            path = urlsplit(row['url']).path.strip('/')
            local = (path + '/index.html' if row['url'].endswith('/') and path
            else path + '.html' if path else 'index.html')
            relative = 'client/public/' + local
            current_path = Path(files['root'], relative)
            if not current_path.exists():
                unmapped.append(row['url'])
                continue
            current = current_path.read_text(encoding='utf-8')
            (found if has_breadcrumb(current[:head_end(current).start()]) else missing).append(row['url'])
        return found, missing, unmapped
    return counts()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', default=str(Path(__file__).resolve().parent.parent))
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--audit-json')
    parser.add_argument('--scope-file', help='One audited indexable URL per line; defaults to the committed audit manifest.')
    args = parser.parse_args()
    root = Path(args.root).resolve()
    routes = core_routes(root)
    scope_file = Path(args.scope_file).resolve() if args.scope_file else root / SCOPE_FILE
    audited_routes = scoped_routes(scope_file)
    assert audited_routes <= routes, 'Le périmètre de l’audit dépasse la whitelist indexable'
    originals = source_snapshots(root)
    excluded, noindex, in_scope_missing, no_head = [], [], [], []
    scope_excluded_targets = []
    rows, written_rows, scope_pages = [], [], []
    json_scripts = 0
    existing_invalid = 0
    for relative, original in sorted(originals.items()):
        local = relative.removeprefix('client/public/')
        is_excluded = local.startswith(EXCLUDED_PREFIXES)
        if is_excluded:
            excluded.append(relative)
        try:
            end = head_end(original).start()
        except ValueError:
            no_head.append(relative)
            continue
        head = original[:end]
        is_noindex = has_noindex(head)
        if is_noindex:
            noindex.append(relative)
        in_scope = norm_route(local) in audited_routes and not is_noindex and not is_excluded
        if norm_route(local) in audited_routes and (is_excluded or is_noindex):
            scope_excluded_targets.append({'url': url_for(relative), 'reason': ', '.join(
                reason for reason, matched in [('EXCLUDED', is_excluded), ('noindex', is_noindex)] if matched)})
        if in_scope:
            scope_pages.append(relative)
        for block in LD.findall(head):
            try:
                json.loads(block)
            except (ValueError, TypeError):
                existing_invalid += 1
        if not in_scope or has_breadcrumb(head):
            continue
        in_scope_missing.append(relative)
        new = inject(original, relative)
        validate_injection(original, new, relative)
        json_scripts += len(MARKED_LD.findall(new))
        p = root / relative
        if p.read_bytes().decode('utf-8') != new:
            if not args.check:
                written_rows.append(relative)
                p.write_bytes(new.encode('utf-8'))
    changed_count = sum((root / item).read_bytes().decode('utf-8') != originals[item] for item in in_scope_missing)
    rows = [item for item in in_scope_missing
            if (root / item).read_bytes().decode('utf-8') != originals[item]]
    residual = [item for item in in_scope_missing
                if not has_breadcrumb((root / item).read_text(encoding='utf-8')[:head_end((root / item).read_text(encoding='utf-8')).start()])]
    if no_head:
        assert all(item not in scope_pages for item in no_head), no_head
    if not args.check:
        assert not residual, residual
    mapped_scope = {norm_route(item.removeprefix('client/public/')) for item in originals
                    if norm_route(item.removeprefix('client/public/')) in audited_routes}
    scope_missing_paths = sorted(audited_routes - mapped_scope)
    assert all(url == '/' for url in scope_missing_paths), scope_missing_paths
    # Positive and negative witnesses are measured, not assumed.
    skipped_existing = [item for item in scope_pages if has_breadcrumb(originals[item][:head_end(originals[item]).start()])]
    existing_witness = 'client/public/5-sinais-instalacao-eletrica-perigosa.html'
    assert existing_witness in skipped_existing or norm_route(existing_witness.removeprefix('client/public/')) not in routes
    for item in excluded + noindex:
        assert (root / item).read_bytes().decode('utf-8') == originals[item], item
    for item, original in originals.items():
        if norm_route(item.removeprefix('client/public/')) not in audited_routes:
            assert (root / item).read_bytes().decode('utf-8') == original, item
    report = {
        'mode': 'archive_head_check' if args.check else 'archive_head_write',
        'all_html': len(originals),
        'scope_file': str(scope_file),
        'audited_indexable_count': len(audited_routes),
        'source_noindex_count': len(noindex),
        'source_excluded_count': len(excluded),
        'core_html_count': sum(norm_route(item.removeprefix('client/public/')) in routes for item in originals),
        'scope_source_indexable_count': len(scope_pages),
        'scope_source_mapped_count': len(mapped_scope),
        'scope_excluded_targets': scope_excluded_targets,
        'scope_source_unmapped': scope_missing_paths,
        'scope_with_breadcrumb_before': len(skipped_existing),
        'scope_missing_before': len(in_scope_missing),
        'changed': changed_count,
        'written': len(written_rows),
        'check': args.check,
        'residual_in_scope_after': len(residual),
        'injected_scripts': json_scripts,
        'injected_json_parse_ok': json_scripts == len(in_scope_missing),
        'outside_head_invariants_ok': True,
        'existing_head_jsonld_invalid_untouched': existing_invalid,
        'changed_files': rows,
        'written_files': written_rows,
        'noindex_files': noindex,
        'excluded_files': excluded,
    }
    if args.audit_json:
        before_found, before_missing, before_unmapped = audit_counts(args.audit_json, {'root': root})
        # Current files after optional write; source archive is the before state.
        after_found, after_missing, after_unmapped = audit_counts(args.audit_json, {'root': root})
        expected_before_found = []
        expected_before_missing = []
        audit_data = json.loads(Path(args.audit_json).read_text(encoding='utf-8'))
        audit_indexable = [row for row in audit_data['ENR_pages'] if not row['noindex']]
        audit_with_before = sum(bool(row.get('breadcrumb')) for row in audit_indexable)
        audit_exceptions = []
        for row in audit_indexable:
            if row['noindex']:
                continue
            path = urlsplit(row['url']).path.strip('/')
            local = (path + '/index.html' if row['url'].endswith('/') and path
                     else path + '.html' if path else 'index.html')
            original = originals.get('client/public/' + local)
            if original is None:
                continue
            end = head_end(original).start()
            (expected_before_found if has_breadcrumb(original[:end]) else expected_before_missing).append(row['url'])
            if not has_breadcrumb(original[:end]):
                reasons = []
                if local.startswith(EXCLUDED_PREFIXES):
                    reasons.append('EXCLUDED')
                if has_noindex(original[:end]):
                    reasons.append('noindex')
                if reasons:
                    audit_exceptions.append({'url': row['url'], 'reason': ', '.join(reasons)})
        projected_injections = sum(not urlsplit(item).path.strip('/').startswith(EXCLUDED_PREFIXES)
                                   for item in expected_before_missing)
        report['audit'] = {
            'source': str(Path(args.audit_json).resolve()),
            'indexable': len(audit_indexable),
            'source_mapped': len(expected_before_found) + len(expected_before_missing),
            'source_unmapped': before_unmapped,
            'source_with_breadcrumb_before': len(expected_before_found),
            'source_missing_before': len(expected_before_missing),
            'source_with_breadcrumb_after': len(after_found),
            'source_missing_after': after_missing,
            'source_unmapped_after': after_unmapped,
            'with_breadcrumb_before': audit_with_before,
            'missing_before': len(audit_indexable) - audit_with_before,
            'with_breadcrumb_after_projected': audit_with_before + projected_injections,
            'missing_after_projected': len(audit_indexable) - audit_with_before - projected_injections,
            'scope_exceptions': audit_exceptions,
        }
    dist = root / 'dist/public'
    if dist.exists():
        dist_index, dist_missing, dist_with, dist_nohead, scope_index, scope_with, scope_missing = [], [], 0, [], [], 0, []
        for relative in originals:
            local = relative.removeprefix('client/public/')
            p = dist / local
            if not p.exists():
                assert norm_route(local) not in audited_routes, relative
                continue
            page = p.read_text(encoding='utf-8')
            try:
                end = head_end(page).start()
            except ValueError:
                assert norm_route(local) not in audited_routes, relative
                dist_nohead.append(local)
                continue
            in_scope = norm_route(local) in audited_routes
            has_markup = has_breadcrumb(page[:end])
            if has_noindex(page[:end]):
                continue
            dist_index.append(local)
            if in_scope:
                scope_index.append(local)
                if has_markup:
                    scope_with += 1
                else:
                    scope_missing.append(local)
            if has_markup:
                dist_with += 1
            else:
                dist_missing.append(local)
        report['build'] = {
            'indexable': len(dist_index),
            'with_breadcrumb': dist_with,
            'missing': dist_missing,
            'no_head': dist_nohead,
            'scope_indexable': len(scope_index),
            'scope_with_breadcrumb': scope_with,
            'scope_missing': scope_missing,
        }
        assert not any(not item.removeprefix('client/public/').startswith(EXCLUDED_PREFIXES) for item in scope_missing), scope_missing
    report_path = root / '_audit/2026-12-25-enr-breadcrumb/report.json'
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'changed': changed_count, 'check': args.check,
                      'scope_indexable': len(scope_pages), 'missing_before': len(in_scope_missing),
                      'noindex': len(noindex), 'excluded': len(excluded),
                      'injected_json_parse_ok': report['injected_json_parse_ok']}, ensure_ascii=False))
    if args.check and changed_count:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
