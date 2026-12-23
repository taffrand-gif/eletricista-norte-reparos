"""ENR 2026-12-23 : alarme + painéis solares hors périmètre (Filipe, écrit, 2026-12-23).
Usage : python3 scripts/fix_alarme_solar_20261223.py <worktree> [--dry] (idempotent)
A. scripts/core-urls-enr.txt : retire les URL alarme + net-metering-portugal (curate-core-noindex => noindex + hors sitemaps).
B. Pages non-alarme : retire les <li> et <a> qui pointent vers une page alarme.
C. Texte mort solaire (titres d'articles sans lien) : <li>…Painéis Solares…</li>, <strong>→ …Painéis Solares…</strong> hors <a>.
D. Affirmations de service solaire : remplacements exacts listés dans EXACT (chaque motif doit être trouvé)."""
import re, sys, os, glob
WT, DRY = sys.argv[1], "--dry" in sys.argv
os.chdir(WT)
log = []
# A
core = "scripts/core-urls-enr.txt"
lines = open(core, encoding="utf-8").read().splitlines(True)
keep = [l for l in lines if not re.search(r"alarm|/blog/net-metering-portugal\s*$", l, re.I)]
log.append(f"A core {len(lines)} -> {len(keep)} (retirées {len(lines)-len(keep)})")
if not DRY: open(core, "w", encoding="utf-8").writelines(keep)
ALREADY = len(lines) == len(keep)  # 2e passage : lot déjà appliqué (idempotence), motifs exacts absents attendus
# B + C
ALARM_FILE = re.compile(r"alarm", re.I)
LI_ALARM = re.compile(r'<li(?:\s[^>]*)?>(?:(?!</?li[\s>]).){0,600}?href="[^"]*alarm[^"]*"(?:(?!</?li[\s>]).){0,600}?</li>', re.I | re.S)
A_ALARM = re.compile(r'<a\s[^>]*href="[^"]*alarm[^"]*"[^>]*>(?:(?!</a>).){0,600}?</a>', re.I | re.S)
LI_SOL = re.compile(r'<li>(?:→ )?[^<]*Painéis Solares[^<]*</li>')
STRONG_SOL = re.compile(r'(<a\s[^>]*>)?<strong>→ [^<]*Painéis Solares[^<]*</strong>')
def strong_rep(m): return m.group(0) if m.group(1) else ""
EXACT = {
 "client/public/todas-perguntas-frequentes.html": [
  (r'<div style="background:#fff;border-radius:10px;padding:20px;margin:15px 0;box-shadow:0 2px 8px rgba\(0,0,0,0\.06\)"><h3 style="color:#FF6B35;margin-top:0">(?:Instalam painéis solares em Vila Real\?|Quantos painéis solares preciso para a minha casa\?|Quanto custa a parte elétrica da instalação solar\?)</h3><p>[^<]*</p></div>', ""),
  (r',\{"@type":"Question","name":"(?:Instalam painéis solares em Vila Real\?|Quantos painéis solares preciso para a minha casa\?|Quanto custa a parte elétrica da instalação solar\?)","acceptedAnswer":\{"@type":"Answer","text":"[^"]*"\}\}', ""),
 ],
 "client/public/blog/net-metering-portugal.html": [
  (r'<head>\n(?!<meta name="robots" content="noindex, follow">)', '<head>\n<meta name="robots" content="noindex, follow">\n'),
  (r'<div class="cta-box"><h3>☀️ Quer painéis solares\?</h3>.*?</div>', ""),
 ],
 "client/public/blog/como-poupar-energia-eletrica.html": [
  (r'<h3>16\. Painéis Solares</h3><p>.*?</p><p>Produz 50-80% da eletricidade consumida\. ROI: 8-12 anos\.</p>', ""),
  (r'<h3>Vale a pena painéis solares\?</h3><p>Sim, ROI 8-12 anos\..*?</p>', ""),
  (r'Instalação LED, painéis solares, domótica\.', "Instalação LED e domótica."),
 ],
 "client/public/blog/manutencao-eletrica-primavera-guia.html": [
  (r'Verificações após inverno, painéis solares, iluminação', "Verificações após inverno, iluminação"),
  (r'Verificações pós-inverno, painéis solares, ', "Verificações pós-inverno, "),
  (r', \{ "@type": "HowToStep", "position": 9, "name": "☀️ Painéis Solares: Verificação de Primavera", "text": "☀️ Painéis Solares: Verificação de Primavera" \}, \{ "@type": "HowToStep", "position": 10,', ', { "@type": "HowToStep", "position": 9,'),
  (r'<li>Inspeção de painéis solares \(se aplicável\)</li>', ""),
  (r'Manutenção exterior e painéis solares</li>', "Manutenção exterior</li>"),
 ],
 "client/public/quadros-eletricos-modernizacao.html": [(r' • Painéis Solares • ', " • ")],
 "client/public/guia-eletricidade.html": [(r'preços, painéis solares, carregadores VE', "preços, carregadores VE")],
 "client/public/guia-completo-eletricidade-tras-os-montes.html": [
  (r'casas antigas, painéis solares, trovoadas', "casas antigas, trovoadas"),
  (r'<li><a href="#paineis">Painéis Solares</a></li>', ""),
 ],
 "client/src/pages/InstalacaoEletrica.tsx": [(r'Videoporteiro, alarme, domótica básica', "Videoporteiro, domótica básica")],
 "client/public/instalacao-eletrica.html": [(r'Videoporteiro, alarme, domótica básica', "Videoporteiro, domótica básica")],
 "client/src/pages/blog/PoupancaEnergiaInverno.tsx": [
  (r'\n\s*<a href="/blog/paineis-solares-tras-os-montes-guia"[^>]*>\s*<h3 className="font-bold text-orange-500 mb-1">Painéis Solares</h3>\s*<p[^>]*>[^<]*</p>\s*</a>', ""),
 ],
}
files = [f for f in glob.glob("client/public/**/*.html", recursive=True) if not ALARM_FILE.search(os.path.basename(f))]
changed = {}
for f in files + [k for k in EXACT if k.endswith(".tsx")]:
    t0 = t = open(f, encoding="utf-8").read()
    n = {}
    if f.endswith(".html"):
        t, n["li_alarm"] = LI_ALARM.subn("", t)
        t, n["a_alarm"] = A_ALARM.subn("", t)
        t, n["li_sol"] = LI_SOL.subn("", t)
        t, n["strong_sol"] = STRONG_SOL.subn(strong_rep, t)
    for rx, rep in EXACT.get(f, []):
        t, k = re.subn(rx, rep, t, flags=re.S)
        if k == 0 and not ALREADY: sys.exit(f"MOTIF EXACT INTROUVABLE {f}: {rx[:70]}")
        n[f"exact:{rx[:30]}"] = k
    if t != t0:
        changed[f] = {k: v for k, v in n.items() if v}
        if not DRY: open(f, "w", encoding="utf-8").write(t)
# E. React : liens alarme du hub de maillage (hub-maillage.json), compteur recalculé
import json
hp = "client/src/data/hub-maillage.json"
raw = open(hp, encoding="utf-8").read(); d = json.loads(raw); nrm = [0]
def walk(x):
    if isinstance(x, dict):
        for v in x.values(): walk(v)
    elif isinstance(x, list):
        b = len(x); x[:] = [i for i in x if not (isinstance(i, dict) and "alarm" in str(i.get("href", "")).lower())]; nrm[0] += b - len(x)
        for v in x: walk(v)
walk(d)
if nrm[0]:
    d["count"] = d["count"] - nrm[0]
    changed[hp] = {"hub_alarm": nrm[0]}
    if not DRY: open(hp, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))
tot = {}
for d in changed.values():
    for k, v in d.items(): tot[k.split(':')[0]] = tot.get(k.split(':')[0], 0) + v
log.append(f"B/C/D fichiers modifiés {len(changed)} ; totaux {tot}")
print("\n".join(log))
open(os.path.join(os.environ.get("TMPDIR", "/tmp"), "enr-alarme-solar-changed.txt"), "w").write("\n".join(f"{f}\t{d}" for f, d in sorted(changed.items())))
