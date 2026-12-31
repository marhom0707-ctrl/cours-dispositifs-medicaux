#!/usr/bin/env python3
"""Construit le site web « Cours Dispositifs Médicaux » (HTML statique, une page par cours).

Usage : python3 build_site.py [--out dist] [--base-url https://exemple.github.io/depot/]

Principe : le kit (dossier kit/) fabrique le contenu des cours (kit/build.py -> une page unique).
Ce script lit ce résultat, en extrait les cours, tableaux et schémas, puis les remet en page :
  index.html            accueil (domaines, mises à jour récentes, outils)
  domaine-<id>.html     un domaine : ses parcours et ses cours
  trame-<id>.html       le modèle à remplir d'une matière (data/trames.json)
  <id-du-cours>.html    un cours (arbre de navigation, sommaire, cours liés, précédent / suivant)
  comparer.html         « même rubrique dans chaque cours »
  planches.html         galerie de tous les schémas
  assets/               feuille de style, script, polices (hébergées ici), index de recherche
  sitemap.xml, robots.txt   (si --base-url est donné)
Le site produit est statique : il s'ouvre depuis un dossier (double-clic) comme sur un hébergeur.
"""
import argparse, html, json, math, os, re, shutil, subprocess, sys, tempfile
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(ROOT, "kit")
ASSETS = os.path.join(ROOT, "assets")

ap = argparse.ArgumentParser()
ap.add_argument("--out", default=os.path.join(ROOT, "dist"))
ap.add_argument("--base-url", default=os.environ.get("SITE_URL", ""), help="adresse publique du site (sitemap, URL canoniques)")
args = ap.parse_args()
OUT = os.path.abspath(args.out)
BASE = args.base_url.rstrip("/") + "/" if args.base_url else ""

CFG = json.load(open(os.path.join(KIT, "courses.json"), encoding="utf-8"))
SITE_TITLE = CFG["site"]["title"]
SITE_EYEBROW = CFG["site"].get("eyebrow", "")
TODAY = __import__("datetime").date.today()
STALE_DAYS = 183   # au-delà (≈ 6 mois) : badge « à revérifier » (calculé dans le navigateur, à la date du jour)

# glossaire (data/glossaire.json) : sert au glossaire, aux infobulles des cours et aux synonymes de la recherche
GL = json.load(open(os.path.join(ROOT, "data", "glossaire.json"), encoding="utf-8"))
GL_CATS = GL["categories"]
GL_ENTRIES = GL["entries"]


def slug(t):
    import unicodedata
    t = unicodedata.normalize("NFD", t.lower())
    return re.sub(r"[^a-z0-9]+", "-", "".join(ch for ch in t if unicodedata.category(ch) != "Mn")).strip("-")


def sec_slug(t):
    """Même calcul que secId dans assets/site.js : les signes non ASCII, dont l'apostrophe ’, sont supprimés."""
    import unicodedata
    t = re.sub(r"[^\x00-\x7f]", "", unicodedata.normalize("NFKD", t)).lower()
    return re.sub(r"^-|-$", "", re.sub(r"[^a-z0-9]+", "-", t))


for e in GL_ENTRIES:
    e["id"] = slug(e["a"][0])
    e.setdefault("tip", True)
    # expression de recherche de l'abréviation dans le texte (pour compter où elle est utilisée)
    if "re" not in e:
        alts = "|".join(re.escape(a) for a in e["a"])
        e["re"] = r"(?<![\w-])(?:" + alts + r")(?![\w-])"
    e["rx"] = re.compile(e["re"], re.I if (e["a"][0][0].isupper() and not any(ch.isupper() for ch in e["a"][0][1:])) else 0)
assert len({e["id"] for e in GL_ENTRIES}) == len(GL_ENTRIES), "identifiants de glossaire en double"

# ---------- ordre des domaines, parcours et cours (identique au kit) ----------
GROUPS = {g["id"]: g for g in CFG["groups"]}
for _t in CFG["tracks"]:
    if _t.get("group") not in GROUPS:
        _t["group"] = "autres"
        GROUPS["autres"] = dict(id="autres", name="Autres cours", short="Autres", desc="")
_gorder = list(GROUPS)
TRACKS = {t["id"]: t for t in sorted(CFG["tracks"], key=lambda t: _gorder.index(t["group"]))}
_torder = list(TRACKS)
COURSES = sorted(CFG["courses"], key=lambda c: _torder.index(c["track"]))
for _tid in _torder:
    for _n, _c in enumerate([c for c in COURSES if c["track"] == _tid], 1):
        _c["n"] = _n
BY_ID = {c["id"]: c for c in COURSES}
for _t in TRACKS.values():
    _t["page"] = "categorie-" + _t["id"]
    _t["courses"] = [c for c in COURSES if c["track"] == _t["id"]]
    _t.setdefault("links", []); _t.setdefault("planned", [])
# catégories affichées : celles qui ont un cours, ou une trame (renvois, sujets à venir)
CATS = [t for t in TRACKS.values() if t["courses"] or t["links"] or t["planned"]]
TRAMES = json.load(open(os.path.join(ROOT, "data", "trames.json"), encoding="utf-8"))
for c in COURSES:
    c["group"] = TRACKS[c["track"]]["group"]

# couleurs par domaine : (clair, sombre). Les domaines inconnus reprennent la couleur de la marque.
GROUP_COLORS = {g["id"]: (g.get("color", g.get("ink", "#0a6c8f")), g.get("color_dark", g.get("dark", "#55c0e2"))) for g in CFG["groups"]}
DEFAULT_COLORS = ("#0a6c8f", "#55c0e2")
PARTS = CFG.get("parts") or [dict(id="all", name="Domaines", desc="")]
SUBJECTS = CFG.get("subjects") or [dict(id="dm", name="Dispositifs médicaux", short="Dispositifs médicaux", desc="", icon="wrench", color="#0a6c8f", color_dark="#55c0e2")]
SUBJ = {x["id"]: x for x in SUBJECTS}
for _g in GROUPS.values():
    _g.setdefault("part", PARTS[0]["id"])
    _g.setdefault("subject", SUBJECTS[0]["id"])
for _p in PARTS:
    _p.setdefault("subject", SUBJECTS[0]["id"])
for c in COURSES:
    c["subject"] = GROUPS[c["group"]]["subject"]
SPAGE = {x["id"]: "matiere-" + x["id"] for x in SUBJECTS}
SUBJ_COURSES = {x["id"]: [c for c in COURSES if c["subject"] == x["id"]] for x in SUBJECTS}
ACTIVE = [x for x in SUBJECTS if SUBJ_COURSES[x["id"]]]   # matières qui ont déjà des cours
CURS = (ACTIVE or SUBJECTS)[0]["id"]                       # matière affichée dans le menu et l'arbre de la page en cours


def set_subj(sid=None):
    global CURS
    CURS = sid if sid in SUBJ else (ACTIVE or SUBJECTS)[0]["id"]


def icon_of(gid):
    name = GROUPS[gid].get("icon") if gid in GROUPS else None
    return f"c-{name}" if name in CAT_ICONS else "c-default"


# icônes des catégories (champ « icon » d'un parcours dans kit/courses.json) : tracés 24 x 24, trait seul
CAT_ICONS = {
    "wrench": '<path d="M14.5 6.5a4 4 0 0 0 5 5L10 21a2.1 2.1 0 0 1-3-3z"/><path d="M14.5 6.5a4 4 0 0 1 5-3l-2.5 2.5.5 2.5 2.5.5L22 6.5"/>',
    "body": '<circle cx="12" cy="4.5" r="2"/><path d="M12 7v7M7 9.5l5-1 5 1M9.5 21l2.5-7 2.5 7"/>',
    "microbe": '<circle cx="12" cy="12" r="4"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1"/>',
    "shield-check": '<path d="M12 3l7 3v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6l7-3z"/><path d="M9 12l2.2 2.2L15.5 10"/>',
    "pill": '<rect x="3.5" y="8.5" width="17" height="7" rx="3.5" transform="rotate(-35 12 12)"/><path d="M9.2 7.2l5.6 9.6"/>',
    "scissors": '<circle cx="6" cy="7" r="2.6"/><circle cx="6" cy="17" r="2.6"/><path d="M8 8.6L20 18M8 15.4L20 6"/>',
    "monitor": '<rect x="3" y="4.5" width="18" height="12" rx="2"/><path d="M8 20h8M12 16.5V20"/><path d="M5.5 11h3l1.5-3 2.5 6 1.5-3h4"/>',
    "brain": '<path d="M9.5 4.5a3 3 0 0 0-3 3 3 3 0 0 0-2 5 3 3 0 0 0 2 5 3 3 0 0 0 3 2.5V4.5z"/><path d="M14.5 4.5a3 3 0 0 1 3 3 3 3 0 0 1 2 5 3 3 0 0 1-2 5 3 3 0 0 1-3 2.5V4.5z"/><path d="M9.5 9.5h-1.5M14.5 9.5H16M9.5 14.5H8M14.5 14.5H16"/>',
    "eye": '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "heart": '<path d="M12 20.5S4 15.8 4 9.8A4.3 4.3 0 0 1 12 7.6a4.3 4.3 0 0 1 8 2.2c0 6-8 10.7-8 10.7z"/>',
    "heart-pulse": '<path d="M12 20.5S4 15.8 4 9.8A4.3 4.3 0 0 1 12 7.6a4.3 4.3 0 0 1 8 2.2c0 6-8 10.7-8 10.7z"/><path d="M7 12h2.5l1.5-2.5 2 5 1.5-2.5H17"/>',
    "intestine": '<path d="M5 5h9a4.5 4.5 0 0 1 0 9H9.5a3 3 0 0 0 0 6H19"/>',
    "wind": '<path d="M3 8h10a3 3 0 1 0-3-3"/><path d="M3 12h15a3 3 0 1 1-3 3"/><path d="M3 16h7"/>',
    "tube": '<path d="M5 19l4-1 10-10a2.5 2.5 0 0 0-3.5-3.5L5.5 14.5 5 19z"/><path d="M13 7l4 4"/>',
    "scale": '<path d="M12 4v16M7 20h10M5 7.5h14"/><path d="M5 7.5l-2.5 6a3 3 0 0 0 5 0z"/><path d="M19 7.5l-2.5 6a3 3 0 0 0 5 0z"/>',
    "badge": '<circle cx="12" cy="12" r="8"/><path d="M8.5 12.5l2.5 2.5 4.5-5"/>',
    "barcode": '<path d="M4 6v12M7 6v12M11 6v12M14 6v12M17 6v12M20 6v12"/><path d="M5.5 6v12M12.5 6v12" stroke-width="2.6"/>',
    "euro": '<circle cx="12" cy="12" r="8"/><path d="M15.5 9.2a3.6 3.6 0 1 0 0 5.6M7.8 11h5M7.8 13.2h5"/>',
    "alert": '<path d="M12 4.5l8.5 15h-17z"/><path d="M12 10v4M12 16.8v.2"/>',
    "package": '<path d="M4 8l8-4 8 4v8l-8 4-8-4z"/><path d="M4 8l8 4 8-4M12 12v8"/>',
    "flask": '<path d="M9.5 4h5M10 4v5l-5 8.8a1.6 1.6 0 0 0 1.4 2.2h11.2a1.6 1.6 0 0 0 1.4-2.2L14 9V4"/><path d="M7.5 15h9"/>',
    "suture": '<path d="M3 12h18"/><path d="M7 8l2 8M12 8l2 8M17 8l2 8"/>',
    "drop": '<path d="M12 3.5s6 6.5 6 10.8a6 6 0 0 1-12 0C6 10 12 3.5 12 3.5z"/><path d="M9.2 14.5a3 3 0 0 0 2.3 2.6"/>',
    "lungs": '<path d="M12 4v7"/><path d="M10 9.5C7 9 4.5 12.5 4.5 17c0 1.8 1.7 2.5 3.2 1.9L10 18V9.5z"/><path d="M14 9.5c3-.5 5.5 3 5.5 7.5 0 1.8-1.7 2.5-3.2 1.9L14 18V9.5z"/>',
    "guidewire": '<path d="M4 19c4.5 0 3-6.5 7-6.5s2.5-6 7.5-6"/><circle cx="19.5" cy="5.5" r="1.4"/>',
    "vessels": '<path d="M12 21v-8M12 13L6 6M12 13l6-7M12 13V4"/><circle cx="6" cy="5.5" r="1"/><circle cx="18" cy="5.5" r="1"/><circle cx="12" cy="3.5" r="1"/>',
    "pulse": '<path d="M3 12h4.5l2.2-6 4 12 2.3-6H21"/>',
    "bone": '<g transform="rotate(-45 12 12)"><path d="M7.5 12h9"/><circle cx="6" cy="10" r="2.1"/><circle cx="6" cy="14" r="2.1"/><circle cx="18" cy="10" r="2.1"/><circle cx="18" cy="14" r="2.1"/></g>',
    "tooth": '<path d="M8 4.5c-2.5 0-4 1.8-4 4.3 0 2 1 3 1.4 5.2.4 2.3.9 5.5 2.6 5.5 1.6 0 1.4-3.6 4-3.6s2.4 3.6 4 3.6c1.7 0 2.2-3.2 2.6-5.5.4-2.2 1.4-3.2 1.4-5.2 0-2.5-1.5-4.3-4-4.3-1.7 0-2.6.9-4 .9S9.7 4.5 8 4.5z"/>',
    "scope": '<circle cx="6" cy="18" r="2.6"/><path d="M8 16l3.5-3.5c2-2 3.2-1 4.7-2.5s1-3.5 4-4"/>',
    "kidney": '<path d="M15.5 4.5c3 .8 4.5 3.7 4 7-.5 3.5-3 6-6 6-2 0-2-2-3.2-2.6S8 14 8 12.2 10 9.8 10 8c0-2.4 2.8-4.2 5.5-3.5z"/><path d="M8 12.2a3 3 0 1 0 0 .01"/>',
    "venus": '<circle cx="12" cy="9" r="5"/><path d="M12 14v7M9 18h6"/>',
    "lens": '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3.4"/><path d="M12 4v2.2M12 17.8V20M4 12h2.2M17.8 12H20"/>',
    "syringe": '<path d="M14.5 5.5l4 4-8.5 8.5-4-4z"/><path d="M16.5 3.5l4 4M6 18l-2.5 2.5M9.5 14.5l1.5 1.5M12 12l1.5 1.5"/>',
    "shield": '<path d="M12 3.5l7 2.8v5.2c0 4.3-2.9 7.3-7 9-4.1-1.7-7-4.7-7-9V6.3z"/><path d="M8.5 12.5c1-1.6 2.2-2.4 3.5-2.4s2.5.8 3.5 2.4c-1 1.6-2.2 2.4-3.5 2.4s-2.5-.8-3.5-2.4z"/>',
    "ear": '<path d="M8 9.5a4 4 0 1 1 8 0c0 2.2-1.6 3-2.6 4.2s-.4 2.6-1.4 4a2.6 2.6 0 0 1-4.6-1.2"/><path d="M10.5 9.5a1.5 1.5 0 0 1 3 0"/>',
    "bolt": '<path d="M13 3L5.5 13.5h5.5L10 21l8-10.5h-5.5z"/>',
}


def esc(s):
    return html.escape(s, quote=True)


def plural(n, mot):
    return f"{n} {mot}{'s' if n > 1 and not mot.endswith(('s', 'x', 'z')) else ''}"


# ---------- 1. page unique fabriquée par le kit ----------
tmp = tempfile.mkdtemp()
single = os.path.join(tmp, "single.html")
r = subprocess.run([sys.executable, os.path.join(KIT, "build.py"), KIT, single], capture_output=True, text=True, cwd=KIT)
if r.returncode != 0 or not os.path.exists(single):
    sys.exit("kit/build.py a échoué :\n" + r.stdout + r.stderr)
print(r.stdout.splitlines()[0])
soup = BeautifulSoup(open(single, encoding="utf-8").read(), "html.parser")
shutil.rmtree(tmp)

VIEWS = {v["id"][len("view-"):]: v for v in soup.find("main").find_all(recursive=False) if v.get("id", "").startswith("view-")}
KIT_FOOT = soup.find("footer", class_="foot").get_text(" ", strip=True)

# ---------- 2. quelle page porte quel identifiant (pour réécrire les liens du kit) ----------
GPAGE = {gid: f"domaine-{gid}" for gid in GROUPS}
idpage = {}
for name, v in VIEWS.items():
    pg = {"accueil": "index"}.get(name, name)
    for el in v.find_all(id=True):
        idpage.setdefault(el["id"], pg)
for gid, pg in GPAGE.items():
    idpage[f"g-{gid}"] = pg
PAGES_KIT = set(VIEWS) | {"accueil"}


def map_href(h, here):
    """« #x » -> « #x » (même page) ou « page.html#x » ; « #cours » -> « cours.html ». None si la cible n'existe pas."""
    if not h.startswith("#") or len(h) == 1:
        return h
    t = h[1:]
    if t == "accueil":
        return "index.html"
    if t in PAGES_KIT:
        return f"{t}.html"
    if t in idpage:
        return h if idpage[t] == here else f"{idpage[t]}.html{h}"
    return None


def fix_links(root, here):
    unknown = set()
    for a in root.find_all("a", href=True):
        new = map_href(a["href"], here)
        if new is None:
            unknown.add(a["href"][1:])
        else:
            a["href"] = new
    return unknown


# ---------- 3. données de chaque cours, extraites des pages du kit ----------
for c in COURSES:
    v = VIEWS[c["id"]]
    c["secs"] = v.find_all("section", class_="sec")
    c["figs"] = len(v.select("figure.schema"))
    c["own"] = c["figs"] - len(v.select("figure.shared"))   # sans les schémas empruntés à un autre cours
    c["srcs"] = len(set(re.findall(r'href="(https?://[^"]+)"', re.sub(r'<figure class="photo".*?</figure>', "", str(v), flags=re.S))))   # sans les crédits photo
    c["words"] = len(re.sub(r"\s+", " ", v.get_text(" ")).split())
    c["minutes"] = max(1, math.ceil(c["words"] / 230))
    c["rel"] = [(a["href"], a.find("b").get_text(), a.find("span").get_text()) for a in v.select("aside.related li a")]
    c["text"] = " ".join(s.get_text(" ") for s in c["secs"])
GROUP_COURSES = {gid: [c for c in COURSES if c["group"] == gid] for gid in GROUPS}
USED_GROUPS = [GROUPS[g] for g in GROUPS if GROUP_COURSES[g]]                                  # domaines qui ont des cours (recherche, comparer, schémas)
NAV_GROUPS = [GROUPS[g] for g in GROUPS if any(t["group"] == g for t in CATS)]                 # domaines affichés dans la navigation
_shorts = [g["short"] for g in USED_GROUPS]
for g in GROUPS.values():   # « Neurologie » existe dans deux matières : on précise laquelle dans les filtres
    g["label"] = f'{g["short"]} ({SUBJ[g["subject"]]["short"].lower()})' if g["subject"] != SUBJECTS[0]["id"] else g["short"]


def ncours(n):
    return plural(n, "cours") if n else "à venir"


# ---------- 3 bis. renvois des catégories ----------
def _norm(t):
    return slug(t).replace("-", " ")


for t in CATS:
    out = []
    for l in t["links"]:
        c = BY_ID[l["to"]]
        sec = next((s for s in c["secs"] if re.search(l["section"], _norm(s["data-title"]))), None) if l.get("section") else None
        if l.get("section") and sec is None:
            sys.exit(f"renvoi sans cible : {t['id']} -> {l['to']} / {l['section']}")
        out.append(dict(href=c["id"] + ".html" + (f'#{sec["id"]}' if sec else ""), course=c, text=l["text"]))
    t["links"] = out


def extras(t, h="h2"):
    """Ce qu'une catégorie montre en plus de ses cours : renvois vers d'autres matières, sujets à venir."""
    o = ""
    if t["links"]:
        o += f'<section class="extra related"><{h}>À lire dans une autre matière</{h}><ul>' + "".join(
            f'<li><a class="g-{l["course"]["group"]}" href="{l["href"]}"><small>{esc(SUBJ[l["course"]["subject"]]["short"])}</small><b>{esc(l["course"]["short"])} {ico("i-arrow")}</b><span>{esc(l["text"])}</span></a></li>' for l in t["links"]) + "</ul></section>"
    if t["planned"]:
        o += f'<section class="extra"><{h}>Cours à écrire</{h}><ul class="planned">' + "".join(f"<li>{esc(x)}</li>" for x in t["planned"]) + "</ul></section>"
    return o


MONTHS = {m: i for i, m in enumerate("janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split(), 1)}


def maj_iso(c):
    m = re.match(r"(\d+)\s+(\S+)\s+(\d{4})", c.get("maj", ""))
    if not m or m.group(2) not in MONTHS:
        return ""
    return f"{int(m.group(3)):04d}-{MONTHS[m.group(2)]:02d}-{int(m.group(1)):02d}"


for c in COURSES:
    c["iso"] = maj_iso(c)


def maj_key(c):
    m = re.match(r"(\d+)\s+(\w+)\s+(\d{4})", c.get("maj", ""))
    return (int(m.group(3)), MONTHS.get(m.group(2), 0), int(m.group(1))) if m else (0, 0, 0)


# ---------- 4. éléments communs ----------
SPRITE = """<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>
<symbol id="i-search" viewBox="0 0 24 24"><circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/></symbol>
<symbol id="i-menu" viewBox="0 0 24 24"><path d="M4 7h16M4 12h16M4 17h16"/></symbol>
<symbol id="i-close" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></symbol>
<symbol id="i-sun" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6L7 7M17 17l1.4 1.4M18.4 5.6L17 7M7 17l-1.4 1.4"/></symbol>
<symbol id="i-moon" viewBox="0 0 24 24"><path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/></symbol>
<symbol id="i-chev" viewBox="0 0 24 24"><path d="M6 9l6 6 6-6"/></symbol>
<symbol id="i-arrow" viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></symbol>
<symbol id="i-up" viewBox="0 0 24 24"><path d="M12 19V5M6 11l6-6 6 6"/></symbol>
<symbol id="i-clock" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/></symbol>
<symbol id="i-layers" viewBox="0 0 24 24"><path d="M12 3l9 5-9 5-9-5 9-5z"/><path d="M3 13l9 5 9-5"/></symbol>
<symbol id="i-link" viewBox="0 0 24 24"><path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/></symbol>
<symbol id="i-doc" viewBox="0 0 24 24"><path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4M10 12h5M10 16h5"/></symbol>
<symbol id="i-compare" viewBox="0 0 24 24"><rect x="3.5" y="4" width="17" height="16" rx="2"/><path d="M3.5 10h17M10 10v10"/></symbol>
<symbol id="i-book" viewBox="0 0 24 24"><path d="M5 4.5h10.5a3 3 0 0 1 3 3V20H8a3 3 0 0 1-3-3z"/><path d="M5 17a3 3 0 0 1 3-3h10.5"/></symbol>
<symbol id="i-grid" viewBox="0 0 24 24"><rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/><rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5"/></symbol>
<symbol id="g-reg" viewBox="0 0 24 24"><path d="M12 3l7 3v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6l7-3z"/><path d="M9 12l2.2 2.2L15.5 10"/></symbol>
<symbol id="g-hop" viewBox="0 0 24 24"><path d="M4 21V9l8-5 8 5v12"/><path d="M9 21v-5h6v5"/><path d="M12 9.5v3M10.5 11h3"/></symbol>
<symbol id="g-coeur" viewBox="0 0 24 24"><path d="M12 20.5S4 15.8 4 9.8A4.3 4.3 0 0 1 12 7.6a4.3 4.3 0 0 1 8 2.2c0 6-8 10.7-8 10.7z"/></symbol>
<symbol id="g-loco" viewBox="0 0 24 24"><path d="M8.5 15.5l7-7"/><circle cx="6.5" cy="15" r="2"/><circle cx="9" cy="17.5" r="2"/><circle cx="17.5" cy="9" r="2"/><circle cx="15" cy="6.5" r="2"/></symbol>
<symbol id="g-visc" viewBox="0 0 24 24"><path d="M5 5h9a4.5 4.5 0 0 1 0 9H9.5a3 3 0 0 0 0 6H19"/></symbol>
<symbol id="g-tete" viewBox="0 0 24 24"><path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></symbol>
<symbol id="g-autres" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8"/></symbol>
<symbol id="c-default" viewBox="0 0 24 24"><path d="M12 3l9 5-9 5-9-5 9-5z"/><path d="M3 13l9 5 9-5"/></symbol>
""" + "".join(f'<symbol id="c-{k}" viewBox="0 0 24 24">{v}</symbol>\n' for k, v in CAT_ICONS.items()) + """
</defs></svg>"""
LOGO = ('<svg viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="8" fill="#0f4c75"/>'
        '<rect x=".75" y=".75" width="30.5" height="30.5" rx="7.25" fill="none" stroke="#22b8d8" stroke-opacity=".55"/>'
        '<path d="M5 17h5.2l2.6-7 4.6 14 2.8-7H27" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>')
FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%230f4c75'/%3E"
           "%3Cpath d='M5 17h5.2l2.6-7 4.6 14 2.8-7H27' fill='none' stroke='white' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E")


def ico(name, cls="i"):
    return f'<svg class="{cls}" aria-hidden="true"><use href="#{name}"/></svg>'


def gicon(gid):
    return f'<span class="gi">{ico(icon_of(gid))}</span>'


def cicon(t, cls="i"):
    name = t.get("icon", "default")
    return ico(f"c-{name}" if name in CAT_ICONS else "c-default", cls)


def cat_tile(t, with_group=False):
    gid = t["group"]
    n = len(t["courses"])
    tag = f'<em>{esc(GROUPS[gid]["short"])}</em>' if with_group else ""
    return (f'<li><a class="ctile g-{gid}" href="{t["page"]}.html"><span class="gi">{cicon(t)}</span>'
            f'<span class="ct"><b>{esc(t["name"])}</b><small>{esc(t.get("sub", ""))}</small></span>{f'<span class="cn">{n}<i>cours</i></span>' if n else f'<span class="soon">À venir</span>'}{tag}</a></li>')


def subj_switch(cls):
    """Rangée de liens vers les matières (la matière courante est mise en avant)."""
    items = ""
    for x in SUBJECTS:
        n = len(SUBJ_COURSES[x["id"]])
        items += (f'<a class="sw s-{x["id"]}{" on" if x["id"] == CURS else ""}" href="{SPAGE[x["id"]]}.html"><span class="gi">{ico("c-" + x["icon"] if x["icon"] in CAT_ICONS else "c-default")}</span>'
                  f'<b>{esc(x["short"])}</b><em>{plural(n, "cours") if n else "bientôt"}</em></a>')
    return f'<nav class="{cls}" aria-label="Matières">{items}</nav>'


def header(current):
    def cur(k):
        return ' aria-current="page"' if current == k else ""
    def mcol(g):
        return (f'<div class="mcol g-{g["id"]}"><a class="mhead" href="{GPAGE[g["id"]]}.html">{gicon(g["id"])}<span><b>{esc(g["name"])}</b>'
                f'<small>{ncours(len(GROUP_COURSES[g["id"]]))}</small></span></a><ul>' +
                "".join(f'<li><a href="{t["page"]}.html">{cicon(t)}<span>{esc(t["name"])}</span><em>{len(t["courses"]) or ""}</em></a></li>' for t in CATS if t["group"] == g["id"]) +
                '</ul></div>')
    cur_groups = [g for g in NAV_GROUPS if g["subject"] == CURS]
    mega = subj_switch("msubj") + "".join(
        f'<section class="mpart{" wide" if len([g for g in cur_groups if g["part"] == pt["id"]]) > 3 else ""}"><h2>{esc(pt["name"])}</h2><div class="mgrid">{"".join(mcol(g) for g in cur_groups if g["part"] == pt["id"])}</div></section>'
        for pt in PARTS if any(g["part"] == pt["id"] for g in cur_groups))
    if not cur_groups:
        mega += f'<p class="msoon">{esc(SUBJ[CURS]["name"])} : les premiers cours arrivent bientôt.</p>'
    return f'''<header class="hdr">
  <div class="hdr-in">
    <button class="hbtn only-narrow" type="button" data-open-tree aria-label="Ouvrir la liste des cours">{ico("i-menu")}</button>
    <a class="brand" href="index.html">{LOGO}<span><b>Cours Santé</b><small>Médecine et pharmacie</small></span></a>
    <nav class="nav" aria-label="Navigation principale">
      <button type="button" data-mega aria-expanded="false" aria-controls="mega"{' aria-current="true"' if current in ("domaine", "categorie", "matiere") else ""}>Parcourir {ico("i-chev")}</button>
      <a href="comparer.html"{cur("comparer")}>Comparer</a>
      <a href="planches.html"{cur("planches")}>Schémas</a>
      <a href="glossaire.html"{cur("glossaire")}>Glossaire</a>
    </nav>
    <div class="hdr-right">
      <button class="search-btn" type="button" data-search aria-label="Rechercher">{ico("i-search")}<span>Rechercher un cours, un terme…</span><kbd>/</kbd></button>
      <button class="hbtn" type="button" data-theme-toggle aria-label="Changer de thème (clair / sombre)">{ico("i-sun", "i theme-ico-sun")}{ico("i-moon", "i theme-ico-moon")}</button>
    </div>
  </div>
  <div class="mega" id="mega" hidden><div class="mega-in">{mega}</div></div>
  <div class="progress" aria-hidden="true"></div>
</header>'''


def tree(cur_course=None, cur_group=None, cur_page=None):
    def cur(p):
        return ' aria-current="page"' if cur_page == p else ""
    groups = []
    last_part = None
    for g in [x for x in NAV_GROUPS if x["subject"] == CURS]:
        gid = g["id"]
        if g["part"] != last_part:
            last_part = g["part"]
            groups.append(f'<p class="tpart">{esc(next(x["name"] for x in PARTS if x["id"] == last_part))}</p>')
        tracks = ""
        for tid, t in TRACKS.items():
            cs = [c for c in COURSES if c["track"] == tid]
            if t["group"] != gid or t not in CATS:
                continue
            items = "".join(
                f'<li><a href="{c["id"]}.html"{" aria-current=" + chr(34) + "page" + chr(34) if c["id"] == cur_course else ""}>{esc(c["short"])}</a></li>'
                for c in cs)
            tracks += f'<a class="tt" href="{t["page"]}.html"{" aria-current=" + chr(34) + "page" + chr(34) if cur_page == t["page"] else ""}>{cicon(t)}{esc(t["name"])}</a>' + (f"<ol>{items}</ol>" if items else "")
        opened = " open" if gid == cur_group else ""
        groups.append(
            f'<details class="tg g-{gid}"{opened}><summary>{gicon(gid)}<span>{esc(g["short"])}</span><em>{len(GROUP_COURSES[gid]) or ""}</em></summary>'
            f'<div class="tg-body"><a class="tg-all" href="{GPAGE[gid]}.html"{" aria-current=" + chr(34) + "page" + chr(34) if cur_page == GPAGE[gid] else ""}>Vue d’ensemble du domaine →</a>{tracks}</div></details>')
    return f'''<nav class="tree" id="tree" aria-label="Parcourir les cours">
  <div class="tree-top"><span>Parcourir les cours</span><button class="hbtn" type="button" data-close-tree aria-label="Fermer">{ico("i-close")}</button></div>
  <div class="tree-body">
    <div class="tree-tools"><a href="index.html"{cur("index")}>Accueil</a><a href="comparer.html"{cur("comparer")}>Comparer les cours</a><a href="planches.html"{cur("planches")}>Schémas</a><a href="glossaire.html"{cur("glossaire")}>Glossaire</a></div>
    {subj_switch("tsubj")}
    <div class="tree-tools"><a href="trame-{CURS}.html"{cur("trame-" + CURS)}>Trame d’un cours</a></div>
    {"".join(groups) or '<p class="tpart">Premiers cours bientôt</p>'}
  </div>
</nav>'''


def footer():
    gl = "".join(f'<li><a href="{SPAGE[x["id"]]}.html">{esc(x["name"])}</a></li>' for x in SUBJECTS)
    return f'''<footer class="foot">
  <div class="foot-in">
    <div><a class="brand" href="index.html">{LOGO}<span><b>Cours Santé</b></span></a>
      <p>Cours de médecine et de pharmacie : dispositifs médicaux, médicaments, anatomie, pathologies, microbiologie et gestes de soin, avec schémas, tableaux comparatifs et questions de révision.</p></div>
    <div><h2>Matières</h2><ul>{gl}</ul></div>
    <div><h2>Outils</h2><ul><li><a href="comparer.html">Comparer les cours</a></li><li><a href="planches.html">Galerie de schémas</a></li><li><a href="glossaire.html">Glossaire</a></li><li><button class="linklike" type="button" data-search>Rechercher (touche /)</button></li></ul></div>
  </div>
  <div class="foot-legal"><p>{esc(KIT_FOOT)} Site pédagogique personnel, non officiel : il ne remplace ni les textes réglementaires en vigueur ni les notices des fabricants. Vérifier la source avant toute décision.</p></div>
</footer>'''


SEARCH_CHIPS = "".join(f'<button class="chip g-{g["id"]}" type="button" data-g="{g["id"]}" aria-pressed="false"><i></i>{esc(g["label"])}</button>' for g in USED_GROUPS)
SEARCH_DLG = f'''<div class="dlg" id="search" role="dialog" aria-modal="true" aria-label="Rechercher dans les cours" hidden>
  <div class="dlg-box">
    <div class="dlg-field">{ico("i-search")}<input id="q" type="search" placeholder="Rechercher un cours ou un terme : LPP, IUD, PEEK…" enterkeyhint="search" autocomplete="off" spellcheck="false" aria-controls="sr"><kbd>Échap</kbd></div>
    <div class="dlg-filter" id="sf" role="group" aria-label="Limiter la recherche à un domaine"><button class="chip" type="button" data-g="all" aria-pressed="true">Tout</button>{SEARCH_CHIPS}</div>
    <div class="dlg-res" id="sr" role="listbox" aria-live="polite"></div>
    <div class="dlg-foot"><span><kbd>↑</kbd><kbd>↓</kbd>naviguer</span><span><kbd>↵</kbd>ouvrir</span><span><kbd>/</kbd>rechercher n’importe où</span></div>
  </div>
</div>'''
THEME_BOOT = ("<script>(function(){var d=document.documentElement,t;try{t=localStorage.getItem('dm-theme')}catch(e){}"
              "if(!t)t=window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';d.setAttribute('data-theme',t)})()</script>")


def page(name, title, desc, body, current="", cls="", gid=None):
    """Assemble une page complète. `body` = contenu entre l'en-tête et le pied de page."""
    url = (BASE if name == "index" else f"{BASE}{name}.html") if BASE else ""
    og = f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n' if url else ""
    classes = " ".join(x for x in (cls, f"g-{gid}" if gid else "") if x)
    return f'''<!DOCTYPE html>
<html lang="fr" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#0a2540">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
{og}<link rel="icon" href="{FAVICON}">
<link rel="stylesheet" href="assets/site.css">
{THEME_BOOT}
</head>
<body class="{classes}" data-page="{name}">
{SPRITE}
<a class="skip" href="#main">Aller au contenu</a>
{body["header"]}
{body["layout"]}
{footer()}
{SEARCH_DLG}
<button class="totop" type="button" aria-label="Haut de page" hidden onclick="window.scrollTo({{top:0}})">{ico("i-up")}</button>
<script src="assets/site.js"></script>
</body>
</html>'''


def crumbs(items):
    lis = "".join(
        f'<li><a href="{h}">{esc(t)}</a></li>' if h else f'<li><span aria-current="page">{esc(t)}</span></li>' for t, h in items)
    return f'<nav aria-label="Fil d’Ariane"><ol class="crumbs">{lis}</ol></nav>'


def course_card(c, tag=None, when=False):
    meta = " · ".join([plural(c["figs"], "schéma"), plural(c["srcs"], "source"), f"{c['minutes']} min"])
    if when:
        meta = f'<span class="when">Mis à jour le <time datetime="{c["iso"]}" data-fresh>{esc(c["maj"])}</time></span>'
    return (f'<li><a class="card g-{c["group"]}" href="{c["id"]}.html"><span class="no">{esc(tag if tag else f"{c["n"]:02d}")}</span>'
            f'<b>{esc(c["short"])}</b><p>{esc(c["summary"])}</p><span class="meta-line">{meta}</span></a></li>')


# ---------- 4 bis. infobulles du glossaire ----------
from bs4 import NavigableString

TIP_BY_ABBR = {a: e for e in GL_ENTRIES if e["tip"] for a in e["a"]}
TIP_RE = re.compile(r"(?<![\w-])(" + "|".join(re.escape(a) for a in sorted(TIP_BY_ABBR, key=len, reverse=True)) + r")(?![\w-])")
TIP_SKIP = {"a", "abbr", "h1", "h2", "h3", "h4", "h5", "h6", "svg", "code", "summary", "th", "button", "kbd", "script", "style", "figcaption", "strong", "b"}


def annotate(secs):
    """Entoure d'une infobulle (<abbr>) la 1re occurrence de chaque sigle du glossaire, hors titres, liens et schémas."""
    seen = set()
    for sec in secs:
        for node in list(sec.find_all(string=True)):
            if not isinstance(node, NavigableString) or node.parent is None:
                continue
            if any(p.name in TIP_SKIP for p in node.parents if p.name):
                continue
            txt = str(node)
            parts, pos = [], 0
            for m in TIP_RE.finditer(txt):
                e = TIP_BY_ABBR[m.group(1)]
                if e["id"] in seen:
                    continue
                seen.add(e["id"])
                ab = BeautifulSoup("", "html.parser").new_tag("abbr", attrs={"class": "gl", "tabindex": "0", "data-g": e["id"]})
                ab.string = m.group(1)
                parts += [txt[pos:m.start()], ab]
                pos = m.end()
            if parts:
                parts.append(txt[pos:])
                node.replace_with(*[NavigableString(x) if isinstance(x, str) else x for x in parts])
    return len(seen)


# ---------- 5. pages ----------
PAGES = {}  # nom -> html
unknown_links = {}


def add_page(name, **kw):
    PAGES[name] = page(name, **kw)


FRESH_DATA = ""


def build_home():
    set_subj()
    global FRESH_DATA
    FRESH_DATA = ('<script type="application/json" id="fresh-data">' + json.dumps(
        [[c["id"], c["short"], c["iso"], c["maj"], c["group"], GROUPS[c["group"]]["short"]] for c in COURSES if c["iso"]],
        ensure_ascii=False, separators=(",", ":")) + "</script>")
    n_fig = sum(c["own"] for c in COURSES)
    n_src = sum(c["srcs"] for c in COURSES)
    scards = ""
    for x in SUBJECTS:
        sid = x["id"]
        cs = SUBJ_COURSES[sid]
        nav = [g for g in NAV_GROUPS if g["subject"] == sid]
        ncat = len([t for t in CATS if GROUPS[t["group"]]["subject"] == sid])
        ng = len(nav)
        stat = (f'<span class="cn">{len(cs)}<i>cours</i></span>' if cs else '<span class="soon">À venir</span>')
        sub = f'{plural(ng, "domaine")} · {plural(ncat, "catégorie")}'
        scards += (f'<li><a class="scard s-{sid}{"" if cs else " empty"}" href="{SPAGE[sid]}.html"><span class="gi">{ico("c-" + x["icon"] if x["icon"] in CAT_ICONS else "c-default")}</span>'
                   f'<span class="sb"><b>{esc(x["name"])}</b><span>{esc(x.get("desc", ""))}</span><small>{sub}</small></span>{stat}</a></li>')
    recent = sorted(COURSES, key=lambda c: maj_key(c), reverse=True)[:6]
    rcards = "".join(course_card(c, tag=GROUPS[c["group"]]["short"], when=True) for c in recent)
    hero = f'''<section class="hero">
  <svg class="hero-pulse" viewBox="0 0 1440 120" preserveAspectRatio="none" aria-hidden="true"><path d="M0 78H430l28-44 40 82 34-70 24 32H820l28-34 36 70 30-54H1440"/></svg>
  <div class="hero-in">
    <p class="eyebrow">{esc(SITE_EYEBROW)}</p>
    <h1>Comprendre le soin, <span>des dispositifs aux maladies</span></h1>
    <p class="lead">Des cours sourcés sur les dispositifs médicaux, les médicaments, l’anatomie, les pathologies, les microbes et les gestes de soin. Avec schémas, tableaux comparatifs et questions de révision.</p>
    <button class="hero-search" type="button" data-search>{ico("i-search")}<span>Rechercher un cours, un terme (LPP, IUD, PEEK…)</span><kbd>/</kbd></button>
    <ul class="stats"><li><b>{len(COURSES)}</b><span>cours</span></li><li><b>{len(ACTIVE)}</b><span>{"matière" if len(ACTIVE) < 2 else "matières"} sur {len(SUBJECTS)}</span></li><li><b>{len(USED_GROUPS)}</b><span>domaines</span></li><li><b>{n_fig}</b><span>schémas</span></li><li><b>{n_src}</b><span>sources</span></li></ul>
  </div>
</section>'''
    tools = f'''<ul class="tools">
  <li><a class="tool" href="comparer.html"><span class="gi">{ico("i-compare")}</span><span><b>Comparer les cours</b><span>Une ligne par cours, une colonne par rubrique : indications, littérature, réglementation, vigilance…</span></span></a></li>
  <li><a class="tool" href="planches.html"><span class="gi">{ico("i-grid")}</span><span><b>Galerie de schémas</b><span>Les {n_fig} schémas, classés par domaine. Un clic ramène au cours.</span></span></a></li>
  <li><a class="tool" href="glossaire.html"><span class="gi">{ico("i-book")}</span><span><b>Glossaire</b><span>{len(GL_ENTRIES)} sigles et termes (LPP, UDI, PMCF…), aussi en infobulle dans les cours.</span></span></a></li>
  <li><button class="tool" type="button" data-search><span class="gi">{ico("i-search")}</span><span><b>Recherche plein texte</b><span>Dans tous les cours, sans accent. Raccourci : touche <kbd class="k">/</kbd> n’importe où.</span></span></button></li>
</ul>'''
    layout = f'''<main id="main">
{hero}
<div class="shell">
  <section class="section" aria-labelledby="h-dom"><div class="section-head"><h2 id="h-dom">Les matières</h2><p>Choisir une matière, puis un domaine et une catégorie.</p></div>
    <ul class="scards">{scards}</ul></section>
  <section class="section" aria-labelledby="h-rec"><div class="section-head"><h2 id="h-rec">Mis à jour récemment</h2><p>Les derniers cours vérifiés sur le web.</p></div><ul class="cards">{rcards}</ul></section>
  <section class="section" id="stale" aria-labelledby="h-stale" hidden><div class="section-head"><h2 id="h-stale">À revérifier</h2><p>Cours mis à jour il y a plus de six mois : la réglementation et les gammes évoluent.</p></div><ul class="cards" id="stale-list"></ul></section>
  <section class="section" aria-labelledby="h-out"><div class="section-head"><h2 id="h-out">Outils</h2></div>{tools}</section>
</div>
</main>'''
    add_page("index", title=SITE_TITLE + " · Médecine et pharmacie", desc="Cours de médecine et de pharmacie : dispositifs médicaux, médicaments, anatomie, pathologies, microbiologie et gestes de soin, avec schémas, tableaux comparatifs et questions de révision.",
             body={"header": header("home"), "layout": tree(cur_page="index") + layout + FRESH_DATA}, current="home")


def build_subject(x):
    sid = x["id"]
    set_subj(sid)
    cs = SUBJ_COURSES[sid]
    gs = [g for g in NAV_GROUPS if g["subject"] == sid]
    bands = ""
    for pt in PARTS:
        pgs = [g for g in gs if g["part"] == pt["id"]]
        if not pgs:
            continue
        bands += f'<div class="part"><h3>{esc(pt["name"])}</h3><p>{esc(pt.get("desc", ""))}</p></div>'
        for g in pgs:
            gid = g["id"]
            cats = [t for t in CATS if t["group"] == gid]
            bands += (f'<section class="dband g-{gid}" id="d-{gid}" aria-labelledby="h-d-{gid}"><header>{gicon(gid)}<div><h2 id="h-d-{gid}"><a href="{GPAGE[gid]}.html">{esc(g["name"])}</a></h2>'
                      f'<p>{esc(g.get("desc", ""))}</p></div><a class="dall" href="{GPAGE[gid]}.html">{ncours(len(GROUP_COURSES[gid]))} {ico("i-arrow")}</a></header>'
                      f'<ul class="ctiles">{"".join(cat_tile(t) for t in cats)}</ul></section>')
    jump = "".join(f'<a class="pill g-{g["id"]}" href="#d-{g["id"]}"><i></i>{esc(g["short"])}</a>' for g in gs)
    n_fig = sum(c["figs"] for c in cs)
    stats = (f'<div class="pills"><span class="pill stat">{plural(len(cs), "cours") if cs else "cours à venir"}</span><span class="pill stat">{plural(len(gs), "domaine")}</span>'
             f'<span class="pill stat">{plural(len([t for t in CATS if GROUPS[t["group"]]["subject"] == sid]), "catégorie")}</span>' + (f'<span class="pill stat">{plural(n_fig, "schéma")}</span>' if n_fig else "") + "</div>")
    tr = TRAMES[sid]
    trame = (f'<a class="trame-link" href="trame-{sid}.html">{ico("i-doc")}<span><b>{esc(tr["titre"])}</b><span>{plural(len(tr["sections"]), "section")} à remplir, avec ce qu’il faut écrire dans chacune.</span></span>{ico("i-arrow")}</a>')
    content = f'{trame}<nav class="jump" aria-label="Aller à un domaine">{jump}</nav>{bands}'
    others = "".join(f'<a class="pill s-{y["id"]}" href="{SPAGE[y["id"]]}.html"><i></i>{esc(y["short"])}</a>' for y in SUBJECTS if y["id"] != sid)
    layout = f'''<div class="shell"><div class="layout">
{tree(cur_page=SPAGE[sid])}
<main id="main">
{crumbs([("Accueil", "index.html"), (x["name"], None)])}
<section class="dhead s-{sid}"><span class="gi">{ico("c-" + x["icon"] if x["icon"] in CAT_ICONS else "c-default")}</span><p class="eyebrow">Matière</p><h1>{esc(x["name"])}</h1><p>{esc(x.get("desc", ""))}</p>{stats}</section>
{content}
<section class="more" aria-label="Autres matières"><h2>Autres matières</h2><div class="pills">{others}</div></section>
</main>
</div></div>'''
    add_page(SPAGE[sid], title=f"{x['name']} · {SITE_TITLE}", desc=f"{x['name']} : {x.get('desc', '')}",
             body={"header": header("matiere"), "layout": layout}, current="matiere", cls=f"has-tree s-{sid}")


def build_domain(g):
    gid = g["id"]
    set_subj(g["subject"])
    cs = GROUP_COURSES[gid]
    cats = [t for t in CATS if t["group"] == gid]
    pills = "".join(f'<a class="pill" href="#c-{t["id"]}">{cicon(t)}{esc(t["name"])}</a>' for t in cats)
    blocks = ""
    for t in cats:
        why = f'<p class="track-why">{esc(t["why"])}</p>' if t.get("why") else ""
        blocks += (f'<section class="track" id="c-{t["id"]}"><div class="track-head"><span class="gi">{cicon(t)}</span><div><h2><a href="{t["page"]}.html">{esc(t["name"])}</a></h2>'
                   f'<span>{esc(t.get("sub", ""))}</span></div><a class="dall" href="{t["page"]}.html">{ncours(len(t["courses"]))} {ico("i-arrow")}</a></div>{why}'
                   + (f'<ul class="cards">{"".join(course_card(c) for c in t["courses"])}</ul>' if t["courses"] else "") + extras(t, "h3") + "</section>")
    others = "".join(f'<a class="pill g-{x["id"]}" href="{GPAGE[x["id"]]}.html"><i></i>{esc(x["short"])}</a>' for x in NAV_GROUPS if x["id"] != gid and x["subject"] == g["subject"])
    n_fig = sum(c["figs"] for c in cs)
    layout = f'''<div class="shell"><div class="layout">
{tree(cur_group=gid, cur_page=GPAGE[gid])}
<main id="main">
{crumbs([("Accueil", "index.html"), (SUBJ[g["subject"]]["short"], SPAGE[g["subject"]] + ".html"), (g["name"], None)])}
<section class="dhead"><span class="gi">{ico(icon_of(gid))}</span><p class="eyebrow">Domaine</p><h1>{esc(g["name"])}</h1><p>{esc(g.get("desc", ""))}</p>
<div class="pills"><span class="pill stat">{plural(len(cs), "cours") if cs else "cours à venir"}</span><span class="pill stat">{plural(len(cats), "catégorie")}</span>{f'<span class="pill stat">{plural(n_fig, "schéma")}</span>' if n_fig else ""}</div>
<nav class="pills pills-cat" aria-label="Catégories du domaine">{pills}</nav></section>
{blocks}
<section class="more" aria-label="Autres domaines"><h2>Autres domaines</h2><div class="pills">{others}</div></section>
</main>
</div></div>'''
    add_page(GPAGE[gid], title=f"{g['name']} · {SITE_TITLE}", desc=f"{g['name']} : {g.get('desc', '')}",
             body={"header": header("domaine"), "layout": layout}, current="domaine", cls="has-tree", gid=gid)


def build_category(t):
    gid = t["group"]
    set_subj(GROUPS[gid]["subject"])
    g = GROUPS[gid]
    cs = t["courses"]
    n_fig = sum(c["figs"] for c in cs)
    minutes = sum(c["minutes"] for c in cs)
    rows = ""
    for c in cs:
        rows += (f'<li><a class="crow" href="{c["id"]}.html"><span class="no">{c["n"]:02d}</span><span class="cbody"><b>{esc(c["title"])}</b><span>{esc(c["summary"])}</span>'
                 f'<span class="meta-line">{esc(c["statut"])}</span>'
                 f'<span class="meta-line">{plural(c["figs"], "schéma")} · {plural(c["srcs"], "source")} · {c["minutes"]} min · mis à jour le <time datetime="{c["iso"]}" data-fresh>{esc(c["maj"])}</time></span></span>{ico("i-arrow")}</a></li>')
    sibs = [x for x in CATS if x["group"] == gid and x is not t]
    sib = ""
    if sibs:
        sib = (f'<section class="more" aria-labelledby="h-sib"><h2 id="h-sib">Autres catégories de « {esc(g["short"])} »</h2><ul class="ctiles">'
               + "".join(cat_tile(x) for x in sibs) + "</ul></section>")
    why = f'<p class="lead">{esc(t["why"])}</p>' if t.get("why") else ""
    stats = (f'<div class="pills"><span class="pill stat">{plural(len(cs), "cours")}</span><span class="pill stat">{plural(n_fig, "schéma")}</span><span class="pill stat">environ {minutes} min de lecture</span></div>'
             if cs else f'<div class="pills"><span class="pill stat">cours à venir</span><a class="pill" href="trame-{g["subject"]}.html">{ico("i-doc")}Trame d’un cours</a></div>')
    layout = f'''<div class="shell"><div class="layout">
{tree(cur_group=gid, cur_page=t["page"])}
<main id="main">
{crumbs([("Accueil", "index.html"), (SUBJ[g["subject"]]["short"], SPAGE[g["subject"]] + ".html"), (g["short"], GPAGE[gid] + ".html"), (t["name"], None)])}
<section class="dhead chead-cat"><span class="gi">{cicon(t)}</span><p class="eyebrow"><a href="{GPAGE[gid]}.html">{esc(g["name"])}</a> · catégorie</p><h1>{esc(t["name"])}</h1><p>{esc(t.get("sub", ""))}</p>{why}
{stats}</section>
{f'<ol class="crows">{rows}</ol>' if rows else ""}
{extras(t)}
{sib}
</main>
</div></div>'''
    add_page(t["page"], title=f"{t['name']} · {g['short']} · {SITE_TITLE}", desc=f"{t['name']} : {t.get('sub', '')}. {plural(len(cs), 'cours') if cs else 'Cours à venir'} en {SUBJ[g['subject']]['name'].lower()}.",
             body={"header": header("categorie"), "layout": layout}, current="categorie", cls="has-tree", gid=gid)


def pn_cat(x, c):
    """Mention de la catégorie du cours voisin quand on en change."""
    return "" if x["track"] == c["track"] else f' · {esc(TRACKS[x["track"]]["name"])}'


def build_course(i, c):
    set_subj(c["subject"])
    gid = c["group"]
    g = GROUPS[gid]
    t = TRACKS[c["track"]]
    sibs = [x for x in COURSES if x["track"] == c["track"]]
    labels = c.get("labels", {})
    spec = "".join(f'<div><dt>{esc(lab)}</dt><dd>{esc(val)}</dd></div>' for lab, val in (
        (labels.get("statut", "Statut"), c["statut"]), (labels.get("fabricant", "Fabricant"), c["fabricant"]),
        (labels.get("repere", "Repère réglementaire"), c["repere"])))
    spec += f'<div class="maj"><dt>Mis à jour</dt><dd><time datetime="{c["iso"]}" data-fresh="long">{esc(c["maj"])}</time></dd></div>'
    facts = (f'<li>{ico("i-clock")}{c["minutes"]} min de lecture</li><li>{ico("i-doc")}{plural(len(c["secs"]), "section")}</li>'
             f'<li>{ico("i-layers")}{plural(c["figs"], "schéma")}</li><li>{ico("i-link")}{plural(c["srcs"], "source")}</li>')
    sib = ""
    if len(sibs) > 1:
        sib = ('<nav class="siblings" aria-label="Cours de la même catégorie"><span class="lab">Dans cette catégorie</span>' +
               "".join(f'<a href="{x["id"]}.html"' + (' aria-current="page"' if x is c else "") + f'>{esc(x["short"])}</a>' for x in sibs) + "</nav>")
    toc_items = "".join(f'<li><a href="#{s["id"]}">{esc(s["data-title"])}</a></li>' for s in c["secs"])
    body = "".join(str(s) for s in c["secs"])
    rel = ""
    if c["rel"]:
        rel = ('<section class="related" aria-labelledby="h-rel"><h2 id="h-rel">Pour aller plus loin</h2><ul>' +
               "".join(f'<li><a href="{h}"><b>{esc(b)} {ico("i-arrow")}</b><span>{esc(txt)}</span></a></li>' for h, b, txt in c["rel"]) + "</ul></section>")
    prev = COURSES[i - 1] if i > 0 and COURSES[i - 1]["subject"] == c["subject"] else None   # on reste dans la matière
    nxt = COURSES[i + 1] if i + 1 < len(COURSES) and COURSES[i + 1]["subject"] == c["subject"] else None
    pn = '<nav class="prevnext" aria-label="Cours précédent et suivant">'
    pn += (f'<a class="pn prev g-{prev["group"]}" href="{prev["id"]}.html"><small>← Cours précédent{pn_cat(prev, c)}</small><b>{esc(prev["short"])}</b></a>' if prev
           else '<a class="pn prev" href="index.html"><small>Retour</small><b>Tous les cours</b></a>')
    pn += (f'<a class="pn next g-{nxt["group"]}" href="{nxt["id"]}.html"><small>Cours suivant →{pn_cat(nxt, c)}</small><b>{esc(nxt["short"])}</b></a>' if nxt
           else '<a class="pn next" href="index.html"><small>Fin du parcours</small><b>Tous les cours</b></a>')
    pn += "</nav>"
    layout = f'''<div class="shell"><div class="layout">
{tree(cur_course=c["id"], cur_group=gid)}
<main id="main">
{crumbs([("Accueil", "index.html"), (SUBJ[c["subject"]]["short"], SPAGE[c["subject"]] + ".html"), (g["short"], GPAGE[gid] + ".html"), (t["name"], t["page"] + ".html"), (c["short"], None)])}
<article>
<header class="chead">
  <p class="kicker"><a class="dom" href="{GPAGE[gid]}.html">{ico(icon_of(gid))}{esc(g["name"])}</a><a class="cat" href="{t["page"]}.html">{cicon(t)}{esc(t["name"])}</a><span>cours {c["n"]} sur {len(sibs)}</span></p>
  <h1>{esc(c["title"])}</h1>
  <p class="lead">{esc(c["summary"])}</p>
  <dl class="spec">{spec}</dl>
  <ul class="facts">{facts}</ul>
  {sib}
</header>
<aside class="fresh" id="fresh" hidden role="note"></aside>
<details class="toc-inline"><summary>Sommaire du cours</summary><ol>{toc_items}</ol></details>
<div class="prose">{body}</div>
{rel}
{pn}
</article>
</main>
<aside class="toc" aria-label="Sommaire du cours"><p class="toc-title">Sur cette page</p><ol>{toc_items}</ol></aside>
</div></div>'''
    add_page(c["id"], title=f"{c['short']} · {SITE_TITLE}", desc=c["summary"],
             body={"header": header("course"), "layout": layout}, current="course", cls="has-tree has-toc", gid=gid)


def chips(sel):
    items = "".join(f'<button class="chip g-{g["id"]}" type="button" data-g="{g["id"]}" aria-pressed="false"><i></i>{esc(g["label"])}</button>' for g in USED_GROUPS)
    return f'<div class="chips" data-filter="{sel}"><button class="chip" type="button" data-g="all" aria-pressed="true">Tous</button>{items}</div>'


def matter(gid):
    """« · Pathologies » après le nom d'un domaine hors dispositifs médicaux (deux matières peuvent avoir le même domaine)."""
    x = SUBJ[GROUPS[gid]["subject"]]
    return "" if x is SUBJECTS[0] else f' · {x["short"]}'


def build_trame(x):
    sid = x["id"]
    set_subj(sid)
    tr = TRAMES[sid]
    name = "trame-" + sid
    rows = "".join(f'<li><b>{esc(q["titre"])}{" <em>si utile</em>" if q.get("option") else ""}</b><span>{esc(q["quoi"])}</span></li>' for q in tr["sections"])
    fiche = "".join(f"<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>" for k, v in tr["fiche"])
    txt = "\n".join(["TITRE DU COURS", "", "FICHE"] + [f"{k} : [{v}]" for k, v in tr["fiche"]] + ["Mis à jour : [date]", ""] +
                    [f'{n}. {q["titre"]}{" (si utile)" if q.get("option") else ""}\n[{q["quoi"]}]\n' for n, q in enumerate(tr["sections"], 1)])
    ex = tr.get("exemple")
    exh = f'<a class="pill" href="{ex}.html">Voir un cours fait sur ce modèle : {esc(BY_ID[ex]["short"])}</a>' if ex else ""
    others = "".join(f'<a class="pill s-{y["id"]}" href="trame-{y["id"]}.html"><i></i>{esc(y["short"])}</a>' for y in SUBJECTS if y["id"] != sid)
    layout = f'''<div class="shell"><div class="layout">
{tree(cur_page=name)}
<main id="main">
{crumbs([("Accueil", "index.html"), (x["name"], SPAGE[sid] + ".html"), ("Trame", None)])}
<section class="dhead s-{sid}"><span class="gi">{ico("i-doc")}</span><p class="eyebrow">Trame · {esc(x["name"])}</p><h1>{esc(tr["titre"])}</h1><p>{esc(tr["intro"])}</p>
<div class="pills"><button class="pill copy" type="button" data-copy="trame-txt">{ico("i-doc")}<span>Copier la trame</span></button>{exh}</div></section>
<section class="extra trame"><h2>La question à garder en tête</h2><p>{esc(tr["question"])}</p></section>
<section class="extra trame"><h2>La fiche en tête de cours</h2><dl class="spec">{fiche}</dl></section>
<section class="extra trame"><h2>Les sections, dans l’ordre</h2><ol class="tsecs">{rows}</ol></section>
<section class="extra trame"><h2>Les schémas à prévoir</h2><p>{esc(tr["schemas"])}</p></section>
<section class="extra trame"><h2>Où chercher d’abord</h2><ul class="planned">{"".join(f"<li>{esc(q)}</li>" for q in tr["sources"])}</ul></section>
<textarea id="trame-txt" hidden readonly>{esc(txt)}</textarea>
<section class="more" aria-label="Autres trames"><h2>Les autres trames</h2><div class="pills">{others}</div></section>
</main>
</div></div>'''
    add_page(name, title=f"{tr['titre']} · {SITE_TITLE}", desc=tr["intro"],
             body={"header": header("matiere"), "layout": layout}, current="matiere", cls=f"has-tree s-{sid}")


def build_compare():
    set_subj()
    v = BeautifulSoup(str(VIEWS["comparer"]), "html.parser").find(True)
    cmps, block = [], v.find("section", class_="block")
    for d in v.find_all("div", class_="cmp"):
        d["class"] = d.get("class", []) + [f"g-{d['data-group']}"]
        d.h3.string = GROUPS[d["data-group"]]["name"] + matter(d["data-group"])
        cmps.append(d)
    unknown_links["comparer"] = fix_links(v, "comparer")
    layout = f'''<div class="shell"><div class="layout">
{tree(cur_page="comparer")}
<main id="main">
{crumbs([("Accueil", "index.html"), ("Comparer les cours", None)])}
<header class="phead"><p class="eyebrow">Lecture transversale</p><h1>Comparer les cours</h1><p>Une ligne par cours, une colonne par rubrique. Le lien « voir » ouvre la section correspondante : indications, littérature, DM du circuit, réglementation, complications, questions de révision.</p></header>
{chips(".cmp")}
{"".join(str(d) for d in cmps)}
{str(block) if block else ""}
</main>
</div></div>'''
    add_page("comparer", title=f"Comparer les cours · {SITE_TITLE}", desc="Une ligne par cours, une colonne par rubrique : lecture transversale des cours.",
             body={"header": header("comparer"), "layout": layout}, current="comparer")


def build_planches():
    set_subj()
    v = BeautifulSoup(str(VIEWS["planches"]), "html.parser").find(True)
    pls = []
    for d in v.find_all("details", class_="pl"):
        d["class"] = d.get("class", []) + [f"g-{d['data-group']}"]
        for li in d.find_all("li", attrs={"data-track": True}):
            li["class"] = li.get("class", []) + [f"g-{TRACKS[li['data-track']]['group']}"]
        d.summary.b.string = GROUPS[d["data-group"]]["name"] + matter(d["data-group"])
        pls.append(d)
    unknown_links["planches"] = fix_links(v, "planches")
    n = sum(c["own"] for c in COURSES)
    layout = f'''<div class="shell"><div class="layout">
{tree(cur_page="planches")}
<main id="main">
{crumbs([("Accueil", "index.html"), ("Schémas", None)])}
<header class="phead"><p class="eyebrow">{n} schémas</p><h1>Galerie de schémas</h1><p>Tous les schémas des cours, classés par domaine. Ouvre un domaine, puis clique sur un schéma pour le retrouver dans son cours.</p><p>Les planches d’anatomie en 3D sont adaptées de <a href="https://www.z-anatomy.com/" rel="noopener">Z-Anatomy</a>, d’après BodyParts3D (DBCLS), sous licence <a href="https://creativecommons.org/licenses/by-sa/4.0/deed.fr" rel="noopener">CC BY-SA 4.0</a> ; les images dérivées gardent cette licence (reins, oreille et cerveau : sources précisées sous la planche). Le modèle est un homme adulte : la taille et la position des organes varient d’une personne à l’autre.</p></header>
{chips("details.pl")}
{"".join(str(d) for d in pls)}
</main>
</div></div>'''
    # la galerie réunit tous les schémas : on raccourcit ce qui se répète des milliers de fois (rendu identique)
    alias = {"--cds-text-secondary": "--a", "--cds-text-primary": "--b", "--cds-chart-axis": "--c", "--cds-chart-reference-tint": "--d", "--cds-chart-categorical-1": "--e", "--cds-chart-grid": "--f"}
    layout = layout.replace(' font-weight="400"', "")
    for full, short in alias.items():
        layout = layout.replace(f"var({full})", f"var({short})")
    layout = layout.replace('<ul class="thumbs">', f'<ul class="thumbs" style="{";".join(f"{s}:var({f})" for f, s in alias.items())}">')
    layout = re.sub(r'(<svg[^>]*?) xmlns="http://www.w3.org/2000/svg"', r"\1", layout)

    def short_text(m):
        tag, cls = m.group(0), []
        if "class=" in tag:
            return tag
        for attr, k in ((' font-size="11.5"', "ts"), (' font-weight="600"', "tw")):
            if attr in tag:
                tag = tag.replace(attr, "")
                cls.append(k)
        return tag.replace("<text", f'<text class="{" ".join(cls)}"', 1) if cls else tag
    layout = re.sub(r"<text[^>]*>", short_text, layout)

    def short_combo(m):
        """Réunit les couples d'attributs les plus fréquents dans une classe d'une lettre."""
        tag = m.group(0)
        for need, k in COMBOS:
            if all(a in tag for a in need) and (need[0].startswith(" class=") or " class=" not in tag):
                for a in need:
                    tag = tag.replace(a, "", 1)
                return re.sub(r"^<(\w+)", rf'<\1 class="{k}"', tag, count=1)
        return tag
    COMBOS = [((' class="tw"', ' fill="var(--b)"', ' font-size="13"'), "h"), ((' class="ts"', ' fill="var(--a)"'), "t"),
              ((' stroke="var(--c)"', ' stroke-width="1.25"', ' fill="var(--d)"'), "k"), ((' stroke="var(--c)"', ' stroke-width="1.25"'), "l"),
              ((' stroke="var(--c)"', ' stroke-width="1.5"', ' fill="none"'), "n")]
    layout = re.sub(r"<(?:text|rect|path)\b[^>]*>", short_combo, layout)
    layout = ("<style>.thumbs .ts,.thumbs .t{font-size:11.5px}.thumbs .tw,.thumbs .h{font-weight:600}.thumbs .h{font-size:13px;fill:var(--b)}.thumbs .t{fill:var(--a)}"
              ".thumbs .k,.thumbs .l{stroke:var(--c);stroke-width:1.25px}.thumbs .k{fill:var(--d)}.thumbs .n{fill:none;stroke:var(--c);stroke-width:1.5px}</style>") + layout
    add_page("planches", title=f"Galerie de schémas · {SITE_TITLE}", desc="Galerie de tous les schémas des cours, classés par domaine.",
             body={"header": header("planches"), "layout": layout}, current="planches")


def build_glossary():
    set_subj()
    # où chaque sigle est utilisé (cours triés par nombre d'occurrences)
    for e in GL_ENTRIES:
        use = sorted(((len(e["rx"].findall(c["text"])), c) for c in COURSES), key=lambda x: -x[0])
        e["use"] = [(n, c) for n, c in use if n]
    items = ""
    for e in sorted(GL_ENTRIES, key=lambda e: slug(e["a"][0])):
        ab = " · ".join(e["a"])
        use = ""
        if e["use"]:
            top = "".join(f'<a href="{c["id"]}.html">{esc(c["short"])}</a>' for _, c in e["use"][:5])
            more = f" et {len(e['use']) - 5} autres" if len(e["use"]) > 5 else ""
            use = f'<p class="gl-use"><span>Dans {plural(len(e["use"]), "cours")} :</span> {top}{more}</p>'
        items += (f'<li class="gl-item" id="g-{e["id"]}" data-group="{e["c"]}"><h3><span class="gl-ab">{esc(ab)}</span><span class="gl-long">{esc(e["l"])}</span></h3>'
                  f'<p>{esc(e["d"])}</p>{use}<span class="gl-cat">{esc(GL_CATS[e["c"]])}</span></li>')
    cats = "".join(f'<button class="chip" type="button" data-g="{k}" aria-pressed="false">{esc(v)}</button>' for k, v in GL_CATS.items())
    layout = f'''<div class="shell"><div class="layout">
{tree(cur_page="glossaire")}
<main id="main">
{crumbs([("Accueil", "index.html"), ("Glossaire", None)])}
<header class="phead"><p class="eyebrow">{len(GL_ENTRIES)} entrées</p><h1>Glossaire</h1><p>Sigles et termes des cours, classés par thème. Dans chaque cours, la première occurrence d’un sigle porte une infobulle (survol, focus ou toucher).</p></header>
<div class="gl-tools"><label class="gl-find">{ico("i-search")}<input id="glq" type="search" placeholder="Filtrer : LPP, charrière, marquage…" autocomplete="off" spellcheck="false" aria-label="Filtrer le glossaire"></label>
<div class="chips" data-filter=".gl-item"><button class="chip" type="button" data-g="all" aria-pressed="true">Tous</button>{cats}</div></div>
<ul class="gl-list" id="gl-list">{items}</ul>
<p class="gl-empty" id="gl-empty" hidden>Aucune entrée ne correspond.</p>
<p class="gl-note">Définitions courtes, rédigées pour situer un terme ; le détail et les sources sont dans les cours. En cas de doute, la référence reste le texte en vigueur.</p>
</main>
</div></div>'''
    add_page("glossaire", title=f"Glossaire · {SITE_TITLE}", desc="Glossaire des sigles et termes des cours : MDR, UDI, LPP, PMCF, ASA…",
             body={"header": header("glossaire"), "layout": layout}, current="glossaire", cls="has-tree")


build_home()
for x in SUBJECTS:
    build_subject(x)
    build_trame(x)
for g in NAV_GROUPS:
    build_domain(g)
for t in CATS:
    build_category(t)
for i, c in enumerate(COURSES):
    wrap = BeautifulSoup("<div></div>", "html.parser").div
    for sec in c["secs"]:
        wrap.append(sec)
    unknown_links[c["id"]] = fix_links(wrap, c["id"])
    c["secs"] = wrap.find_all("section", class_="sec", recursive=False)
    c["tips"] = annotate(c["secs"])
    rel = []
    for h, b, txt in c["rel"]:
        new = map_href(h, c["id"])
        if new is None:
            unknown_links[c["id"]].add(h[1:])
        rel.append((new or h, b, txt))
    c["rel"] = rel
    build_course(i, c)
build_compare()
build_planches()
build_glossary()

# ---------- 6. index de recherche ----------
# Deux niveaux : un petit fichier « cœur » (cours, titres de sections, glossaire, synonymes) chargé à l'ouverture de la recherche,
# puis le texte intégral, un fichier par domaine, chargé seulement pour les domaines cherchés.
cidx = {c["id"]: i for i, c in enumerate(COURSES)}
core_secs, texts = [], {g["id"]: [] for g in USED_GROUPS}
for c in COURSES:
    for sec in c["secs"]:
        text = re.sub(r"\s+", " ", sec.get_text(" ")).replace(" ,", ",").replace(" .", ".").strip()
        text = re.sub(r"^#\s*", "", text)
        # l'ancre se déduit du titre (site.js, secId) : on ne l'écrit que si elle diffère, pour alléger l'index
        auto = sec["id"] == f'{c["id"]}-{sec_slug(sec["data-title"])}'
        core_secs.append([cidx[c["id"]], sec["data-title"]] if auto else [cidx[c["id"]], sec["data-title"], sec["id"]])
        texts[c["group"]].append(text)
# noms de domaine et de catégorie : non répétés pour chaque cours, site.js les reprend de « groups » et de « cats »
_kidx = {t["id"]: i for i, t in enumerate(CATS)}
courses_idx = [{"p": c["id"], "t": c["title"], "s": c["short"], "m": c["summary"], "g": c["group"], "k": _kidx[c["track"]]} for c in COURSES]
cats_idx = [{"id": t["id"], "name": t["name"], "sub": t.get("sub", ""), "g": t["group"], "gn": GROUPS[t["group"]]["label"], "href": t["page"] + ".html", "n": len(t["courses"])} for t in CATS]
groups_idx = [{"id": g["id"], "name": g["name"] + matter(g["id"]), "short": g["label"], "n": len(GROUP_COURSES[g["id"]]), "href": GPAGE[g["id"]] + ".html", "len": sum(len(t) for t in texts[g["id"]])} for g in USED_GROUPS]


def syn_terms(e):
    """Termes équivalents d'une entrée du glossaire : sigles, forme longue, contenu des parenthèses, synonymes ajoutés."""
    terms = list(e["a"]) + [re.sub(r"\s*\([^)]*\)", "", e["l"]).strip()] + re.findall(r"\(([^)]+)\)", e["l"]) + e.get("s", [])
    out = []
    for t in terms:
        if t and t not in out:
            out.append(t)
    return out


# les titres de sections répétés (« L’essentiel en bref »…) sont écrits une fois dans une table ; site.js les remet en place
_n = {}
for r in core_secs:
    _n[r[1]] = _n.get(r[1], 0) + 1
sec_titles = [t for t, k in _n.items() if k > 1]
_pos = {t: i for i, t in enumerate(sec_titles)}
core_secs = [[r[0], _pos.get(r[1], r[1])] + r[2:] for r in core_secs]
gl_idx = [{"id": e["id"], "a": " · ".join(e["a"]), "l": e["l"], "d": e["d"]} for e in GL_ENTRIES]
syn_idx = [syn_terms(e) for e in GL_ENTRIES]
core_js = "window.__SEARCH__=" + json.dumps({"courses": courses_idx, "sections": core_secs, "st": sec_titles, "groups": groups_idx, "cats": cats_idx, "gl": gl_idx, "syn": syn_idx},
                                           ensure_ascii=False, separators=(",", ":")) + ";"
text_js = {gid: f'(window.__ST=window.__ST||{{}})[{json.dumps(gid)}]=' + json.dumps(t, ensure_ascii=False, separators=(",", ":")) + ";"
           for gid, t in texts.items() if t}
n_sections = len(core_secs)

# ---------- 7. feuille de style (source + couleurs de domaine) ----------
css = open(os.path.join(ASSETS, "fonts", "fonts.css"), encoding="utf-8").read()
css += open(os.path.join(ASSETS, "site.css"), encoding="utf-8").read()
light = "".join(f"--c-{gid}:{GROUP_COLORS.get(gid, DEFAULT_COLORS)[0]};" for gid in GROUPS)
dark = "".join(f"--c-{gid}:{GROUP_COLORS.get(gid, DEFAULT_COLORS)[1]};" for gid in GROUPS)
css += "\n/* couleurs de domaine (générées) */\n:root{" + light + "}\n:root[data-theme=\"dark\"]{" + dark + "}\n"
for x in SUBJECTS:
    light += ""
css += "".join(f":root{{--c-s-{x['id']}:{x['color']};}}:root[data-theme=\"dark\"]{{--c-s-{x['id']}:{x['color_dark']};}}.s-{x['id']}{{--track:var(--c-s-{x['id']});}}\n" for x in SUBJECTS)
for gid in GROUPS:
    css += (f".g-{gid}{{--track:var(--c-{gid});--track-bright:var(--c-{gid});--cds-chart-categorical-1:var(--c-{gid});"
            f"--cds-chart-reference-tint:color-mix(in srgb,var(--c-{gid}) 11%,var(--surface));}}\n")

# ---------- 8. écriture ----------
if os.path.exists(OUT):
    shutil.rmtree(OUT)
os.makedirs(os.path.join(OUT, "assets"))
open(os.path.join(OUT, "assets", "site.css"), "w", encoding="utf-8").write(css)
shutil.copy(os.path.join(ASSETS, "site.js"), os.path.join(OUT, "assets", "site.js"))
shutil.copytree(os.path.join(ASSETS, "anatomie"), os.path.join(OUT, "assets", "anatomie"))   # images des planches d'anatomie
shutil.copytree(os.path.join(ASSETS, "photos"), os.path.join(OUT, "assets", "photos"))         # photos de DM (kit/photos.json)
shutil.copytree(os.path.join(ASSETS, "fonts"), os.path.join(OUT, "assets", "fonts"), ignore=shutil.ignore_patterns("fonts.css"))
open(os.path.join(OUT, "assets", "search-core.js"), "w", encoding="utf-8").write(core_js)
open(os.path.join(OUT, "assets", "glossaire.js"), "w", encoding="utf-8").write(
    "window.__GL=" + json.dumps({e["id"]: [" · ".join(e["a"]), e["l"], e["d"]] for e in GL_ENTRIES}, ensure_ascii=False, separators=(",", ":")) + ";")
for gid, js in text_js.items():
    open(os.path.join(OUT, "assets", f"search-{gid}.js"), "w", encoding="utf-8").write(js)
sizes = {}
for name, h in PAGES.items():
    open(os.path.join(OUT, name + ".html"), "w", encoding="utf-8").write(h)
    sizes[name] = len(h.encode("utf-8"))
if BASE:
    names = sorted(PAGES, key=lambda p: (p != "index", p))
    urls = "".join(f"  <url><loc>{BASE}{'' if p == 'index' else p + '.html'}</loc></url>\n" for p in names)
    open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")
    open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n")
open(os.path.join(OUT, ".nojekyll"), "w").write("")

print(f"{len(PAGES)} pages écrites dans {OUT} ({sum(sizes.values()) // 1024} Ko de HTML ; la plus lourde : "
      f"{max(sizes, key=sizes.get)} {max(sizes.values()) // 1024} Ko)")
print(f"index de recherche : {len(courses_idx)} cours, {n_sections} sections, cœur {os.path.getsize(os.path.join(OUT, 'assets', 'search-core.js')) // 1024} Ko "
      f"+ texte {sum(os.path.getsize(os.path.join(OUT, 'assets', f'search-{g}.js')) for g in text_js) // 1024} Ko en {len(text_js)} fichiers (chargés par domaine)")
stale = [c for c in COURSES if c["iso"] and (TODAY - __import__("datetime").date.fromisoformat(c["iso"])).days > STALE_DAYS]
print(f"fraîcheur : {len(stale)} cours de plus de 6 mois" + (" : " + ", ".join(c["id"] for c in stale) if stale else "") + f" ; {sum(c['tips'] for c in COURSES)} infobulles de glossaire")
if stale and os.environ.get("GITHUB_ACTIONS"):
    print(f"::warning title=Cours à revérifier::{len(stale)} cours ont plus de six mois : " + ", ".join(c["id"] for c in stale[:12]) + (" …" if len(stale) > 12 else ""))
broken = {k: sorted(v) for k, v in unknown_links.items() if v}
if broken:
    print("LIENS INTERNES SANS CIBLE :")
    for pg, ts in broken.items():
        print("  ", pg, ts)
    sys.exit(1)
