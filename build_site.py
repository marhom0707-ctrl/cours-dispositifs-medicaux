#!/usr/bin/env python3
"""Construit le site web multi-pages « Cours Dispositifs Médicaux ».

Usage : python3 build_site.py [--out dist] [--base-url https://exemple.github.io/depot/]

Principe : le kit (dossier kit/) sait fabriquer une page unique (kit/build.py). Ce script
l'appelle, puis découpe le résultat en vraies pages HTML :
  index.html        accueil (domaines et parcours)
  comparer.html     tableaux « même rubrique dans chaque cours »
  planches.html     galerie de tous les schémas
  <id-du-cours>.html  une page par cours
  assets/           feuille de style, script, index de recherche
  sitemap.xml, robots.txt  (seulement si --base-url est donné)
Les liens internes « #cours-section » sont réécrits en « cours.html#cours-section ».
Le site produit est statique : il s'ouvre aussi bien depuis un dossier (double-clic) que sur un hébergeur.
"""
import argparse, html, json, os, re, shutil, subprocess, sys, tempfile
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(ROOT, "kit")

ap = argparse.ArgumentParser()
ap.add_argument("--out", default=os.path.join(ROOT, "dist"))
ap.add_argument("--base-url", default=os.environ.get("SITE_URL", ""), help="adresse publique du site (pour sitemap.xml)")
args = ap.parse_args()
OUT = os.path.abspath(args.out)
BASE = args.base_url.rstrip("/") + "/" if args.base_url else ""

CFG = json.load(open(os.path.join(KIT, "courses.json"), encoding="utf-8"))
SITE_TITLE = CFG["site"]["title"]
COURSE = {c["id"]: c for c in CFG["courses"]}

# ---------- 1. page unique fabriquée par le kit ----------
tmp = tempfile.mkdtemp()
single = os.path.join(tmp, "single.html")
r = subprocess.run([sys.executable, os.path.join(KIT, "build.py"), KIT, single], capture_output=True, text=True, cwd=KIT)
if r.returncode != 0 or not os.path.exists(single):
    sys.exit("kit/build.py a échoué :\n" + r.stdout + r.stderr)
print(r.stdout.splitlines()[0])
soup = BeautifulSoup(open(single, encoding="utf-8").read(), "html.parser")
shutil.rmtree(tmp)

css = soup.find("style").get_text()
top = soup.find("header", class_="top")
foot = soup.find("footer", class_="foot")
_p = soup.new_tag("p")
_p.string = ("Site pédagogique personnel, non officiel : il ne remplace ni les textes réglementaires en vigueur ni les notices "
             "des fabricants. Vérifier la source avant toute décision.")
foot.append(_p)
views = [v for v in soup.find("main").find_all(recursive=False) if v.get("id", "").startswith("view-")]

# ---------- 2. quelle page porte quel identifiant ----------
def page_of_view(v):
    name = v["id"][len("view-"):]
    return "index" if name == "accueil" else name

idpage = {}
for v in views:
    pg = page_of_view(v)
    for el in v.find_all(id=True):
        idpage.setdefault(el["id"], pg)
    idpage.setdefault(v["id"][len("view-"):], pg)  # « #droit » = page du cours
PAGES = {page_of_view(v) for v in views}
idpage["accueil"] = "index"


def fix_links(root, here):
    """Réécrit les liens « #x » : même page -> inchangé ; autre page -> « page.html#x »."""
    unknown = set()
    for a in root.find_all("a", href=True):
        h = a["href"]
        if not h.startswith("#") or len(h) == 1:
            continue
        t = h[1:]
        if t == "accueil":
            a["href"] = "#main" if here == "index" else "index.html"
            continue
        if t in PAGES:  # « #droit », « #comparer »
            a["href"] = "#main" if t == here else f"{t}.html"
            continue
        pg = idpage.get(t)
        if pg is None:
            unknown.add(t)
            continue
        a["href"] = h if pg == here else f"{pg}.html{h}"
    return unknown


# ---------- 3. index de recherche (chargé à la demande) ----------
index = []
for v in views:
    pg = page_of_view(v)
    if "course" not in v.get("class", []):
        continue
    for sec in v.find_all("section", class_="sec"):
        text = re.sub(r"\s+", " ", sec.get_text(" ")).replace(" ,", ",").replace(" .", ".").strip()
        text = re.sub(r"^#\s*", "", text)
        index.append({"p": pg, "id": sec["id"], "c": v["data-course"], "t": sec["data-title"], "x": text})

# ---------- 4. gabarit de page ----------
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700&'
         'family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:ital,wght@0,400;0,500;0,600;1,400&display=swap" rel="stylesheet">')
FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' "
           "fill='%23584e8a'/%3E%3Ctext x='16' y='22' font-family='sans-serif' font-size='16' font-weight='700' text-anchor='middle' "
           "fill='white'%3EDM%3C/text%3E%3C/svg%3E")
DESC_HOME = ("Cours sur les dispositifs médicaux : un cours par famille de dispositifs, de la réglementation à la pharmacie "
             "hospitalière, avec schémas, tableaux comparatifs et questions de révision.")


def meta_for(pg, v):
    if pg == "index":
        return SITE_TITLE, DESC_HOME
    if pg == "comparer":
        return f"Comparer les cours · {SITE_TITLE}", "Une ligne par cours, une colonne par rubrique : lecture transversale des cours."
    if pg == "planches":
        return f"Planches · {SITE_TITLE}", "Galerie de tous les schémas des cours, classés par domaine."
    c = COURSE[pg]
    return f"{c['short']} · {SITE_TITLE}", c["summary"]


def active_nav(pg, v):
    if pg == "index":
        return "accueil"
    if pg in ("comparer", "planches"):
        return pg
    return "g-" + v["data-in"]


def render_page(v):
    pg = page_of_view(v)
    title, desc = meta_for(pg, v)
    v = BeautifulSoup(str(v), "html.parser").find(True)
    v.attrs.pop("hidden", None)
    for p in v.find_all("p", class_="doc-link"):  # liens vers les documents d'origine : privés, inutiles en ligne
        p.decompose()
    unknown = fix_links(v, pg)
    hd = BeautifulSoup(str(top), "html.parser").find(True)
    fix_links(hd, pg)
    for a in hd.find_all("a", attrs={"data-nav": True}):
        if a["data-nav"] == active_nav(pg, v):
            a["aria-current"] = "page"
    url = (BASE if pg == "index" else f"{BASE}{pg}.html") if BASE else ""
    og = (f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n' if url else "")
    page = f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:title" content="{html.escape(title, quote=True)}">
<meta property="og:description" content="{html.escape(desc, quote=True)}">
{og}<link rel="icon" href="{FAVICON}">
{FONTS}
<link rel="stylesheet" href="assets/site.css">
</head>
<body data-page="{pg}">
<a class="skip" href="#main">Aller au contenu</a>
{hd}
<main id="main">
{v}
</main>
{foot}
<script src="assets/site.js"></script>
</body>
</html>'''
    return pg, page, unknown


# ---------- 5. écriture ----------
if os.path.exists(OUT):
    shutil.rmtree(OUT)
os.makedirs(os.path.join(OUT, "assets"))
open(os.path.join(OUT, "assets", "site.css"), "w", encoding="utf-8").write(css)
shutil.copy(os.path.join(ROOT, "assets", "site.js"), os.path.join(OUT, "assets", "site.js"))
open(os.path.join(OUT, "assets", "search-index.js"), "w", encoding="utf-8").write(
    "window.__SEARCH_INDEX__=" + json.dumps(index, ensure_ascii=False, separators=(",", ":")) + ";")

broken = {}
sizes = {}
for v in views:
    pg, page, unknown = render_page(v)
    open(os.path.join(OUT, pg + ".html"), "w", encoding="utf-8").write(page)
    sizes[pg] = len(page.encode("utf-8"))
    if unknown:
        broken[pg] = sorted(unknown)

if BASE:
    urls = "".join(f"  <url><loc>{BASE}{'' if p == 'index' else p + '.html'}</loc></url>\n" for p in sorted(PAGES, key=lambda p: (p != "index", p)))
    open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")
    open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n")
open(os.path.join(OUT, ".nojekyll"), "w").write("")

total = sum(sizes.values())
print(f"{len(PAGES)} pages écrites dans {OUT} ({total // 1024} Ko de HTML ; la plus lourde : "
      f"{max(sizes, key=sizes.get)} {max(sizes.values()) // 1024} Ko)")
print(f"index de recherche : {len(index)} sections, {os.path.getsize(os.path.join(OUT, 'assets', 'search-index.js')) // 1024} Ko")
if broken:
    print("LIENS INTERNES SANS CIBLE :")
    for pg, ts in broken.items():
        print("  ", pg, ts)
    sys.exit(1)
