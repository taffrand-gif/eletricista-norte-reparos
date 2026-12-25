#!/usr/bin/env python3
"""Preuve locale ENR : population audit figée, BFS des liens <a> de dist/public.
Pas un crawl HTTP ni une preuve de production. Lancer après npm run build.
L'accueil baseline est figé dans baseline_home_links.json (HEAD avant ce lot).
"""
import collections
import html
import json
import re
import sys
import urllib.parse as up
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / "_audit/2026-12-25-enr-maillage"
DOMAIN = "https://eletricista-norte-reparos.pt"
SOURCE = Path("/Users/admin/norte-concurrents-2026-12-25/audit_4sites_20261225.json")
MAILLAGE = Path("/Users/admin/norte-concurrents-2026-12-25/maillage_4sites_20261225.json")
public = ROOT / "dist/public"
audit = json.loads(SOURCE.read_text())
maillage = json.loads(MAILLAGE.read_text())["ENR"]
pages = [p["url"] for p in audit["ENR_pages"] if p.get("status") == 200 and not p.get("noindex")]
gate_text = (AUDIT / "GATES.md").read_text()
gate_targets = {DOMAIN + path for path in re.findall(r"^\| `(/[^`]+)` \|", gate_text, re.M)}
assert len(gate_targets) == 42, len(gate_targets)
extra = {DOMAIN + "/blog"} | set(maillage["orphans_urls"]) | {url for url, _ in maillage["deep_urls"]} | gate_targets
extra |= {url for url, _ in maillage.get("deep_urls", [])}
pages += sorted(extra - set(pages))
pages = [DOMAIN + "/" if url.rstrip("/") == DOMAIN else url.rstrip("/") for url in pages]
known = {DOMAIN + "/"} | set(pages)
page_files = {url: public / ("blog/index.html" if url == DOMAIN + "/blog" else url.removeprefix(DOMAIN).lstrip("/") + ".html") for url in pages}
page_files[DOMAIN + "/"] = public / "index.html"
baseline_home_links = json.loads((AUDIT / "baseline_home_links.json").read_text())


def normalize(href, page):
    if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
        return None
    parsed = up.urlsplit(up.urljoin(page, html.unescape(href.strip())))
    if parsed.netloc != "eletricista-norte-reparos.pt":
        return None
    path = re.sub(r"\.html$", "", parsed.path or "/")
    if path.endswith("/") and path != "/":
        path = path[:-1]
    return DOMAIN + path


def links_of(text, page):
    text = re.sub(r"<script\b.*?</script>", "", text, flags=re.S | re.I)
    links = {normalize(href, page) for href in re.findall(r'<a\b[^>]*href="([^"]+)"', text, re.I)}
    return {link for link in links if link and link != page}


def bfs(home_baseline=False):
    graph = {}
    for url, file in page_files.items():
        if file.exists():
            if home_baseline and url == DOMAIN + "/":
                graph[url] = {normalize(href, url) for href in baseline_home_links} - {None, url}
            else:
                graph[url] = links_of(file.read_text(), url)
    queue = collections.deque([DOMAIN + "/"])
    depths = {DOMAIN + "/": 0}
    while queue:
        url = queue.popleft()
        for target in graph.get(url, ()):
            if target in known and target not in depths:
                depths[target] = depths[url] + 1
                queue.append(target)
    inbound = collections.Counter(target for links in graph.values() for target in links)
    deep = sorted((url, depths.get(url, "unreachable")) for url in pages if url not in depths or depths[url] > 3)
    result = {
        "scope": "LOCAL_BFS_DIST_PUBLIC_NOT_PRODUCTION",
        "population": len(pages),
        "known": len(known),
        "fetched_html": len(graph),
        "orphans": sum(inbound[url] == 0 for url in pages),
        "unreachable_or_depth_gt3": len(deep),
        "depth_distribution": dict(collections.Counter(str(depths.get(url, "unreachable")) for url in pages)),
        "targets": [{"url": url, "depth": depths.get(url, "unreachable")} for url in pages],
        "deep_urls": deep,
    }
    return result


baseline = bfs(home_baseline=True)
result = bfs()
footer = (ROOT / "client/src/components/Footer.tsx").read_text()
array = re.search(r"const footerBlogLinks = \[(.*?)\];", footer, re.S).group(1)
footer_links = set(re.findall(r"href: '([^']+)'", array))
home = (ROOT / "client/public/home.html").read_text()
nav = re.search(r'<nav aria-label="Guias e artigos do blog".*?</nav>', home, re.S).group(0)
home_links = set(re.findall(r'href="([^"]+)"', nav))
assert footer_links == home_links, footer_links ^ home_links
assert len(footer_links) == 28
assert all(not href.endswith(".html") for href in footer_links)
baseline_hrefs = set(re.findall(r'<a\b[^>]*href="([^"]+)"', home)) - set(baseline_home_links)
existing_blog_links = set(re.findall(r'href="(/blog/[^"#?]+)"', (ROOT / "client/public/blog/index.html").read_text()))
missing_blog_links = {url.removeprefix(DOMAIN) for url in gate_targets if url.startswith(DOMAIN + "/blog/")} - existing_blog_links
missing_files = []
for url in sorted(gate_targets):
    path = url.removeprefix(DOMAIN).lstrip("/")
    file = ROOT / "client/public" / (path + ".html" if path != "blog" else "blog/index.html")
    if not file.exists():
        missing_files.append(str(file.relative_to(ROOT)))
bad_depths = {url: result["targets"][pages.index(url)]["depth"] for url in sorted(gate_targets) if result["targets"][pages.index(url)]["depth"] == "unreachable" or result["targets"][pages.index(url)]["depth"] > 3}
baseline_depths = {row["url"]: row["depth"] for row in baseline["targets"]}
baseline_unreachable = {url for url, depth in baseline_depths.items() if depth == "unreachable"}
assert len(baseline_unreachable) == 2, len(baseline_unreachable)  # Main #847/#849 avait déjà rendu 39 des 41 URL prod atteignables.
summary = {
    "scope": result["scope"],
    "base": "audit ENR_pages 200 indexable + blog/orphelins explicités",
    "baseline_home": "HEAD avant lot, figé dans baseline_home_links.json",
    "population": result["population"],
    "known": result["known"],
    "fetched_html": result["fetched_html"],
    "before": {key: baseline[key] for key in ("orphans", "unreachable_or_depth_gt3", "depth_distribution")},
    "after": {key: result[key] for key in ("orphans", "unreachable_or_depth_gt3", "depth_distribution")},
    "gate_targets": len(gate_targets),
    "targets_at_depth_lte3": len(gate_targets) - len(bad_depths),
    "baseline_unreachable_remaining": len(baseline_unreachable - {url for url, depth in [(row["url"], row["depth"]) for row in result["targets"]] if depth != "unreachable"}),
    "bad_depths": bad_depths,
    "existing_source_files_missing": missing_files,
    "footer_block_links": len(footer_links),
    "new_home_hrefs": sorted(baseline_hrefs),
    "footer_static_parity": footer_links == home_links,
    "existing_blog_index_missing_targets": sorted(missing_blog_links),
}
(AUDIT / "baseline_local.json").write_text(json.dumps(baseline, ensure_ascii=False, indent=2) + "\n")
(AUDIT / "local_bfs_after.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
(AUDIT / "local_bfs_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
print(json.dumps(summary, ensure_ascii=False, indent=2))
assert not (missing_files or bad_depths or missing_blog_links), summary
print("GATE_LOCAL_EXIT=0")
