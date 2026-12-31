#!/usr/bin/env python3
"""Assemble le site « Cours Dispositifs Médicaux » à partir des cours exportés."""
import re, html, json, unicodedata, sys, os
from bs4 import BeautifulSoup, NavigableString

KIT, OUT = sys.argv[1], sys.argv[2]
SRC, SVG = f"{KIT}/src", f"{KIT}/svg"

CFG = json.load(open(f"{KIT}/courses.json", encoding="utf-8"))
PHOTOS = json.load(open(f"{KIT}/photos.json", encoding="utf-8")) if os.path.exists(f"{KIT}/photos.json") else {}
GROUPS = {g["id"]: g for g in CFG["groups"]}
for _tr in CFG["tracks"]:
    if _tr.get("group") not in GROUPS:  # parcours sans domaine : rangé dans « Autres »
        _tr["group"] = "autres"
        GROUPS["autres"] = dict(id="autres", name="Autres cours", short="Autres", desc="", pastel="#e8ecef", ink="#4a5a66", dark="#c3d0d9")
_gorder = list(GROUPS)
TRACKS = {t["id"]: t for t in sorted(CFG["tracks"], key=lambda t: _gorder.index(t["group"]))}
_order = list(TRACKS)
COURSES = sorted(CFG["courses"], key=lambda c: _order.index(c["track"]))  # stable : garde l'ordre du fichier dans un parcours
for _t in _order:
    for _n, _c in enumerate([c for c in COURSES if c["track"] == _t], 1):
        _c["n"] = _n
# rubriques communes aux cours (même trame) : clé -> motif cherché dans le titre de section
THEMES = [
    ("L’essentiel en bref", r"essentiel"),
    ("Rappels cliniques", r"^rappels"),
    ("Indications", r"^indications"),
    ("Le geste pas à pas", r"pas a pas"),
    ("Ce que dit la littérature", r"litterature"),
    ("DM et DMI du circuit", r"dmi? (affilies )?du circuit|dm et dmi"),
    ("Réglementation et achats", r"^reglementation"),
    ("Complications et vigilance", r"^complications"),
    ("Tableau comparatif", r"^tableau comparatif"),
    ("Questions pour réviser", r"points a retenir"),
    ("Sources", r"^sources"),
]
XREF = [tuple(x) for x in CFG["xref"]]


def slug(s):
    s = unicodedata.normalize("NFKD", html.unescape(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()).strip()


def esc(s):
    return html.escape(s, quote=True)


# ---------- lecture des cours ----------
svg_files = {}
for c in COURSES:
    for k, node in enumerate(c["figs"], 1):
        base = f"{SVG}/{c['id']}_w{k}"
        if os.path.exists(base + ".json"):  # schéma décrit en JSON : généré (voir SCHEMAGEN.md)
            import schemagen
            svg_files[(c['id'], node)] = schemagen.render(json.load(open(base + ".json", encoding="utf-8")), f"{c['id']}_w{k}")
        else:  # SVG écrit à la main (schémas anatomiques ou illustratifs)
            svg_files[(c['id'], node)] = open(base + ".svg", encoding="utf-8").read()

for c in COURSES:
    soup = BeautifulSoup(open(f"{SRC}/{c['id']}.html", encoding="utf-8").read(), "html.parser")
    soup.h1.decompose()
    first = soup.find("p")
    if first and first.find("time"):
        first.decompose()
    for sp in soup.find_all("span", attrs={"data-atom": True}):
        sp.unwrap()
    sections, cur = [], None
    for el in list(soup.children):
        if isinstance(el, NavigableString):
            if not el.strip():
                continue
        if getattr(el, "name", None) == "h2":
            title = el.get_text()
            cur = dict(title=title, slug=slug(title), nodes=[])
            sections.append(cur)
        elif cur is not None:
            cur["nodes"].append(el)
    c["sections"] = sections
    c["figures"] = []
    c["linked"] = set()

by_id = {c["id"]: c for c in COURSES}


def subject_of(c):
    return GROUPS[TRACKS[c["track"]]["group"]].get("subject")


FACTORY = BeautifulSoup("", "html.parser")


def find_section(course, pattern):
    for s in course["sections"]:
        if re.search(pattern, norm(s["title"])):
            return s
    return None


def sec_hash(course, s):
    return f"{course['id']}-{s['slug']}"


# ---------- transformation du contenu ----------
# motifs préparés une fois : mot entier, pluriel admis (« fibula » mais pas « fibulaire »)
XREF_RX = {term: re.compile(r"(?<![^\W\d_])" + re.escape(term) + r"(?![^\W\d_](?<![sx])|[sx][^\W\d_])") for term, _, _ in XREF}


def crosslink(course, sec_soup):
    """Premier passage de chaque terme d'un autre cours -> lien interne."""
    done, full = set(), sec_soup.get_text()
    for term, target, pat in XREF:
        if term not in full:   # tri rapide : la plupart des termes sont absents de la section
            continue
        rx = XREF_RX[term]
        if target == course["id"] or term.lower() in done:
            continue
        tc = by_id[target]
        other = subject_of(tc) != subject_of(course)   # vers une autre matière : un seul lien par cours et par cible
        if other and target in course["linked"]:
            continue
        ts = find_section(tc, pat) if pat else None
        href = "#" + (sec_hash(tc, ts) if ts else tc["id"])
        for t in sec_soup.find_all(string=rx):
            if t.find_parent(["a", "h3", "figure", "th"]):
                continue
            i = rx.search(t).start()
            a = FACTORY.new_tag("a", href=href, **{"class": "xref", "title": f"Voir le cours {tc['short']}"})
            a.string = term
            before, after = t[:i], t[i + len(term):]
            t.replace_with(NavigableString(before), a, NavigableString(after))
            done.add(term.lower())
            if other:
                course["linked"].add(target)
            break


def render_section(course, s, fig_counter):
    box = BeautifulSoup("", "html.parser")
    wrap = box.new_tag("div")
    box.append(wrap)
    for n in s["nodes"]:
        wrap.append(n)
    for a in wrap.find_all("a", href=True):
        a["rel"] = "noopener"
    for t in wrap.find_all("table"):
        d = box.new_tag("div", **{"class": "table-wrap", "tabindex": "0", "role": "region", "aria-label": "Tableau"})
        t.wrap(d)
    for f in wrap.find_all("figure"):
        node = f.get("data-embed", "").split("/")[-1]
        owner, _, name = node.rpartition(":")   # « cours:figure » = schéma emprunté à un autre cours
        svg = svg_files.get((owner or course['id'], name))
        if not svg:
            if owner:
                raise SystemExit(f"schéma emprunté introuvable : {course['id']} -> {node}")
            continue
        fig_counter[0] += 1
        fid = f"{course['id']}-schema-{fig_counter[0]}"
        cap = f.figcaption.get_text() if f.figcaption else ""
        label = re.search(r'aria-label="([^"]*)"', svg).group(1)
        course["figures"].append(dict(id=fid, svg=svg, cap=cap, label=html.unescape(label), sec=s, ref=(owner or course["id"], name), shared=bool(owner)))
        new = BeautifulSoup(
            f'<figure class="schema{' shared' if owner else ''}" id="{fid}"><div class="schema-scroll">{svg}</div>'
            f'<figcaption><span class="fig-no">Schéma {fig_counter[0]}</span> {esc(cap)}</figcaption></figure>', "html.parser")
        f.replace_with(new)
    crosslink(course, wrap)
    for f in wrap.find_all("figure", attrs={"data-photos": True}):   # photos de DM, décrites dans photos.json
        ids = f["data-photos"].split()
        for i in ids:
            if i not in PHOTOS:
                raise SystemExit(f"photo inconnue : {course['id']} -> {i}")
        f.replace_with(BeautifulSoup(f'<div class="photos">{"".join(photo_card(i) for i in ids)}</div>', "html.parser"))
    return wrap.decode_contents()


def photo_card(i):
    """Une photo : image (cliquable, en grand), légende et crédit obligatoire (auteur, source, licence)."""
    p = PHOTOS[i]
    src = f"assets/photos/{i}.webp"
    lic = f'<a href="{p["licence_url"]}" rel="noopener license">{esc(p["licence"])}</a>' if p["licence_url"] else esc(p["licence"])
    mod = f", {esc(p['modif'])}" if p.get("modif") else ""
    return (f'<figure class="photo" id="photo-{i}"><a class="photo-img" href="{src}" target="_blank" rel="noopener" aria-label="Agrandir : {esc(p["titre"])}">'
            f'<img src="{src}" alt="{esc(p["alt"])}" width="{p["w"]}" height="{p["h"]}" loading="lazy" decoding="async"></a>'
            f'<figcaption><b>{esc(p["titre"])}</b><span>{esc(p["texte"])}</span>'
            f'<small>Photo : {esc(p["auteur"])}, <a href="{esc(p["source"])}" rel="noopener">{esc(p["via"])}</a>, {lic}{mod}</small></figcaption></figure>')


for c in COURSES:
    counter = [0]
    for s in c["sections"]:
        s["html"] = render_section(c, s, counter)
    all_html = re.sub(r'<figure class="photo".*?</figure>', "", "".join(s["html"] for s in c["sections"]), flags=re.S)   # un crédit photo n'est pas une source du cours
    c["n_sources"] = len(set(re.findall(r'href="(https?://[^"]+)"', all_html)))

# ---------- rubriques transversales ----------
matrix = []
for label, pat in THEMES:
    row = [(c, find_section(c, pat)) for c in COURSES if c.get("grille", True)]
    if sum(1 for _, s in row if s) >= 2:
        matrix.append((label, row))


def related(course):
    out = []
    for r in course.get("related", []):
        cc = by_id[r["to"]]
        s = find_section(cc, r["section"]) if r.get("section") else None
        out.append((cc, "#" + (sec_hash(cc, s) if s else cc["id"]), r["text"]))
    return out


# ---------- HTML ----------
def plural(n, mot):
    return f"{n} {mot}{'s' if n > 1 else ''}"


def course_card(c):
    return f'''<li><a class="card-link" href="#{c['id']}">
    <span class="card-no">{c['n']}</span>
    <span class="card-body">
      <span class="card-title">{esc(c['short'])}</span>
      <span class="card-sum">{esc(c['summary'])}</span>
      <span class="card-meta">{plural(len(c['figures']), 'schéma')} · {plural(c['n_sources'], 'source')}</span>
    </span>
  </a></li>'''


def group_courses(gid):
    return [c for c in COURSES if TRACKS[c["track"]]["group"] == gid]


def used_groups():
    return [g for g in GROUPS.values() if group_courses(g["id"])]


def home():
    tiles = "".join(
        f'''<li data-group="{g['id']}"><a class="tile" href="#g-{g['id']}"><b>{esc(g['name'])}</b><span>{esc(g['desc'])}</span><em>{len(group_courses(g['id']))} cours</em></a></li>'''
        for g in used_groups())
    blocks = []
    for g in used_groups():
        tracks = []
        for tid, t in TRACKS.items():
            cs = [c for c in COURSES if c["track"] == tid]
            if t["group"] != g["id"] or not cs:
                continue
            tracks.append(f'''<section class="track">
  <header class="track-head"><h3>{esc(t['name'])}</h3><p>{esc(t['sub'])}</p></header>
  <ol class="cards">{''.join(course_card(c) for c in cs)}</ol>
</section>''')
        blocks.append(f'''<section class="group" id="g-{g['id']}" data-group="{g['id']}" aria-labelledby="h-{g['id']}">
  <header class="group-head"><h2 id="h-{g['id']}">{esc(g['name'])}</h2><a href="#accueil" class="up">Haut de page ↑</a></header>
  <div class="tracks">{''.join(tracks)}</div>
</section>''')
    total_src = sum(c["n_sources"] for c in COURSES)
    n_fig = sum(not f["shared"] for c in COURSES for f in c["figures"])
    return f'''<section id="view-accueil" class="view">
  <header class="hero">
    <p class="eyebrow">{esc(CFG["site"]["eyebrow"])}</p>
    <h1>{esc(CFG["site"]["title"])}</h1>
    <p class="hero-sub">{len(COURSES)} cours · {n_fig} schémas · {total_src} sources. Choisis un domaine.</p>
  </header>
  <ul class="tiles">{tiles}</ul>
  {''.join(blocks)}
</section>'''


def compare():
    # équivalences Abbott / Biosense Webster
    fx, sa = by_id["flexability"], by_id["smartablate"]
    fxc = "#" + sec_hash(fx, find_section(fx, r"circuit autour"))
    sac = "#" + sec_hash(sa, find_section(sa, r"le circuit"))
    equiv = f'''<section class="block" aria-labelledby="h-equiv">
  <p class="eyebrow">Lien entre les deux cours de rythmologie</p>
  <h2 id="h-equiv">Un même circuit d’ablation, deux fournisseurs</h2>
  <p class="lead">Chaque cours décrit une pièce différente du même circuit. Ce tableau met les équivalents face à face ; les cases soulignées ouvrent le cours correspondant.</p>
  <div class="table-wrap" tabindex="0" role="region" aria-label="Équivalences Abbott et Biosense Webster"><table class="equiv">
    <thead><tr><th>Rôle dans le circuit</th><th>Abbott</th><th>Biosense Webster</th></tr></thead>
    <tbody>
      <tr><td>Cathéter d’ablation irrigué</td><td><a class="xref" href="#flexability">FlexAbility SE</a></td><td><a class="xref" href="{sac}">ThermoCool SmartTouch et SF</a></td></tr>
      <tr><td>Générateur de radiofréquence</td><td><a class="xref" href="{fxc}">Ampere</a></td><td><a class="xref" href="#smartablate">SmartAblate</a></td></tr>
      <tr><td>Pompe d’irrigation</td><td><a class="xref" href="{fxc}">Cool Point</a></td><td><a class="xref" href="#smartablate">Pompe SmartAblate, tubulure SAT001</a></td></tr>
      <tr><td>Cartographie 3D</td><td><a class="xref" href="{fxc}">EnSite</a></td><td><a class="xref" href="{sac}">CARTO 3</a></td></tr>
    </tbody></table></div>
</section>'''
    tables = ""
    for g in used_groups():
        cs = [c for c in group_courses(g["id"]) if c.get("grille", True)]
        if not cs:
            continue
        labels = [label for label, _ in matrix]
        head = "".join(f'<th>{esc(label)}</th>' for label in labels)
        rows = ""
        for c in cs:
            cells = ""
            for label, row in matrix:
                s = next((s for cc, s in row if cc is c), None)
                cells += (f'<td><a class="go" href="#{sec_hash(c, s)}" title="{esc(s["title"])}" aria-label="{esc(c["short"])} : {esc(s["title"])}">voir</a></td>'
                          if s else '<td class="none"><span aria-label="absent de ce cours">–</span></td>')
            rows += f'<tr><th scope="row"><a href="#{c["id"]}">{esc(c["short"])}</a></th>{cells}</tr>'
        tables += f'''<div class="cmp" data-group="{g['id']}"><h3>{esc(g['name'])}</h3>
  <div class="table-wrap" tabindex="0" role="region" aria-label="Rubriques : {esc(g['name'])}"><table class="matrix">
    <thead><tr><th>Cours</th>{head}</tr></thead><tbody>{rows}</tbody></table></div></div>'''
    return f'''<section id="view-comparer" class="view" hidden>
  <header class="hero"><p class="eyebrow">Lecture transversale</p><h1>Comparer les cours</h1>
  <p class="hero-sub">Une ligne par cours, une colonne par rubrique. « voir » ouvre la section.</p></header>
  {tables}{equiv}
</section>'''


def planches():
    """Chaque schéma une seule fois. Une planche d'anatomie reprise par un cours d'anatomie est rangée dans ce cours."""
    moved = {f["ref"] for c in COURSES if subject_of(c) == "anatomie" for f in c["figures"] if f["shared"] and f["ref"][1].startswith("anat")}
    parts, k, seen = "", 0, set()
    for g in used_groups():
        thumbs, n = "", 0
        for c in group_courses(g["id"]):
            for f in c["figures"]:
                if (subject_of(c) != "anatomie" if f["ref"] in moved else f["shared"]) or f["ref"] in seen:
                    continue
                seen.add(f["ref"])
                k += 1
                n += 1
                svg = f["svg"].replace('id="', f'id="t{k}-').replace("url(#", f"url(#t{k}-")
                svg = re.sub(r' (?:role="img"|aria-label="[^"]*")', "", svg, count=2)   # vignette masquée aux lecteurs d'écran, titre répété dessous
                svg = re.sub(r"(</?(?:text|g|rect|path|line|circle|svg)\b[^>]*>)\s+(?=<)", r"\1", svg)
                if "Dessin original" in svg:   # dessin d'anatomie à la main : même traitement, sans ses légendes
                    svg = re.sub(r"<text\b.*?</text>", "", svg, flags=re.S)
                photo = re.search(r'<image [^>]*href="(assets/anatomie/[^"]+)"', svg)
                if photo:   # planche d'anatomie : l'image seule, chargée à l'affichage (légendes illisibles en vignette)
                    svg = f'<img src="{photo.group(1)}" alt="" loading="lazy" decoding="async">'
                thumbs += f'''<li data-track="{c['track']}"><a class="thumb" href="#{f['id']}"><span class="thumb-svg" aria-hidden="true">{svg}</span>
  <span class="thumb-cap"><b>{esc(f['label'])}</b><span>{esc(c['short'])} · {esc(f['sec']['title'])}</span></span></a></li>'''
        if n:
            parts += f'''<details class="pl" data-group="{g['id']}"><summary><b>{esc(g['name'])}</b><span>{plural(n, 'schéma')}</span></summary><ul class="thumbs">{thumbs}</ul></details>'''
    return f'''<section id="view-planches" class="view" hidden>
  <header class="hero"><p class="eyebrow">{k} schémas</p><h1>Planches</h1>
  <p class="hero-sub">Ouvre un domaine, puis clique sur un schéma pour le retrouver dans son cours.</p></header>
  {parts}
</section>'''


def LB(c, key, default):
    return c.get("labels", {}).get(key, default)


def course_view(i, c):
    t = TRACKS[c["track"]]
    siblings = [x for x in COURSES if x["track"] == c["track"]]
    toc = "".join(f'<li><a href="#{sec_hash(c, s)}">{esc(s["title"])}</a></li>' for s in c["sections"])
    body = "".join(
        f'<section class="sec" id="{sec_hash(c, s)}" data-title="{esc(s["title"])}"><h2><a class="anchor" href="#{sec_hash(c, s)}" aria-label="Lien vers cette section">#</a>{esc(s["title"])}</h2>{s["html"]}</section>'
        for s in c["sections"])
    rel = "".join(
        f'<li><a href="{h}"><b>{esc(cc["short"])}</b><span>{esc(txt)}</span></a></li>' for cc, h, txt in related(c))
    prev = COURSES[i - 1] if i > 0 else None
    nxt = COURSES[i + 1] if i + 1 < len(COURSES) else None
    pn = '<nav class="prevnext" aria-label="Cours précédent et suivant">'
    pn += f'<a class="pn prev" href="#{prev["id"]}"><span>Cours précédent</span><b>{esc(prev["short"])}</b></a>' if prev else '<a class="pn prev" href="#accueil"><span>Retour</span><b>Tous les cours</b></a>'
    pn += f'<a class="pn next" href="#{nxt["id"]}"><span>Cours suivant</span><b>{esc(nxt["short"])}</b></a>' if nxt else '<a class="pn next" href="#accueil"><span>Fin du parcours</span><b>Tous les cours</b></a>'
    pn += "</nav>"
    g = GROUPS[t["group"]]
    sib = "".join(f'<a href="#{x["id"]}"' + (' aria-current="true"' if x is c else '') + f'>{esc(x["short"])}</a>' for x in siblings)
    sib = f'<nav class="siblings" aria-label="Cours du même parcours">{sib}</nav>' if len(siblings) > 1 else ""
    return f'''<article id="view-{c['id']}" class="view course" data-track="{c['track']}" data-in="{g['id']}" data-course="{esc(c['short'])}" hidden>
  <header class="course-head">
    <p class="eyebrow"><a href="#accueil">Accueil</a> / <a href="#g-{g['id']}">{esc(g['name'])}</a> / {esc(t['name'])} · cours {c['n']} sur {len(siblings)}</p>
    <h1>{esc(c['title'])}</h1>
    <p class="hero-sub">{esc(c['summary'])}</p>
    <dl class="meta">
      <div><dt>{esc(LB(c, 'statut', 'Statut'))}</dt><dd>{esc(c['statut'])}</dd></div>
      <div><dt>{esc(LB(c, 'fabricant', 'Fabricant'))}</dt><dd>{esc(c['fabricant'])}</dd></div>
      <div><dt>{esc(LB(c, 'repere', 'Repère réglementaire'))}</dt><dd>{esc(c['repere'])}</dd></div>
      <div><dt>Mis à jour</dt><dd>{esc(c['maj'])}</dd></div>
    </dl>
    {('<p class="doc-link"><a href="' + c['doc'] + '" rel="noopener">Ouvrir le document d’origine, modifiable</a></p>') if c.get('doc') else ''}
    {sib}
  </header>
  <div class="course-grid">
    <nav class="toc" aria-label="Sommaire du cours"><p class="toc-title">Sommaire</p><ol>{toc}</ol></nav>
    <div class="prose">
      <aside class="related" aria-label="Cours liés"><p class="toc-title">Cours liés</p><ul>{rel}</ul></aside>
      {body}
      {pn}
    </div>
  </div>
</article>'''


nav = "".join(f'<a href="#g-{g["id"]}" data-nav="g-{g["id"]}" data-group="{g["id"]}">{esc(g["short"])}</a>' for g in used_groups())
nav += '<a class="tool" href="#comparer" data-nav="comparer">Comparer</a><a class="tool" href="#planches" data-nav="planches">Planches</a>'
views = home() + compare() + planches() + "".join(course_view(i, c) for i, c in enumerate(COURSES))
ids = json.dumps([c["id"] for c in COURSES])

CSS = open(f"{KIT}/site.css", encoding="utf-8").read()
def _vars(key_ink, soft):
    return "".join(f"--g-{g['id']}:{g[key_ink]};--s-{g['id']}:{soft(g)};" for g in GROUPS.values())


_light = _vars("ink", lambda g: g["pastel"])
_dark = _vars("dark", lambda g: f"color-mix(in srgb, {g['dark']} 16%, #1d1b26)")
CSS += "\n:root{" + _light + "}"
CSS += "@media (prefers-color-scheme: dark){:root:not([data-theme=\"light\"]){" + _dark + "}}:root[data-theme=\"dark\"]{" + _dark + "}"
_sel = [(f'[data-group="{g}"],[data-in="{g}"]', g) for g in GROUPS] + [(f'[data-track="{t}"]', TRACKS[t]["group"]) for t in TRACKS]
CSS += "".join(f"{s}{{--track:var(--g-{g});--soft:var(--s-{g});--cds-chart-categorical-1:var(--g-{g});--cds-chart-reference-tint:var(--s-{g})}}" for s, g in _sel)
JS = open(f"{KIT}/site.js", encoding="utf-8").read().replace("__COURSE_IDS__", ids)

page = f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cours Dispositifs Médicaux</title>
<meta name="claude:search" content="Site de cours sur les dispositifs médicaux : un cours par famille de dispositifs, de la réglementation à la pharmacie hospitalière, avec des schémas, des tableaux comparatifs et des questions de révision. On y navigue par domaine et par parcours, on compare les cours rubrique par rubrique et on parcourt une galerie de schémas. Présentation sobre en pastels, avec thème clair et sombre ; aussi appelé classeur de cours DM.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700&family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:ital,wght@0,400;0,500;0,600;1,400&display=swap" rel="stylesheet">
<style>
{CSS}
</style>
</head>
<body>
<a class="skip" href="#main">Aller au contenu</a>
<header class="top">
  <a class="brand" href="#accueil"><span class="brand-mark" aria-hidden="true">DM</span><span>Cours Dispositifs Médicaux</span></a>
  <nav class="top-nav" aria-label="Domaines"><a href="#accueil" data-nav="accueil">Accueil</a>{nav}</nav>
  <div class="search">
    <label class="sr" for="q">Chercher dans les cours</label>
    <input id="q" type="search" placeholder="Chercher : LPP, tubulure, PEEK…" autocomplete="off">
    <ul id="results" class="results" hidden></ul>
  </div>
</header>
<main id="main">
{views}
</main>
<footer class="foot"><p>Contenu repris des cours tels qu’ils ont été rédigés, sans réécriture. Les mentions « n.d. » et « donnée fabricant » viennent des cours d’origine.</p></footer>
<script>
{JS}
</script>
</body>
</html>'''
open(OUT, "w", encoding="utf-8").write(page)
print("écrit", OUT, len(page) // 1024, "Ko")
for c in COURSES:
    print(c["id"], len(c["sections"]), "sections", len(c["figures"]), "schémas", c["n_sources"], "sources",
          "| renvois:", len(re.findall(r'class="xref"', "".join(s["html"] for s in c["sections"]))))
print("rubriques:", [(l, [bool(s) for _, s in r]) for l, r in matrix])
