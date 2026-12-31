#!/usr/bin/env python3
"""Contrôle du site construit (dist/). N'affiche que les problèmes.
1) liens internes : le fichier cible existe et l'ancre est bien dans la page cible ;
2) poids : budgets par page et par fichier de l'index de recherche ;
3) glossaire : chaque infobulle renvoie à une entrée existante ;
4) navigateur (playwright) : erreurs JS, débordement horizontal sur téléphone, recherche (synonymes, fautes de frappe, filtre
   par domaine), infobulles, badge « à revérifier » (date simulée), thème sombre.
Usage : python3 check_site.py [dist]"""
import os, re, sys
from bs4 import BeautifulSoup

D = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "dist"))
pages = {f: open(os.path.join(D, f), encoding="utf-8").read() for f in os.listdir(D) if f.endswith(".html")}
ids = {f: set(re.findall(r'\sid="([^"]+)"', h)) for f, h in pages.items()}
problems = []
for f, h in pages.items():
    for href in set(re.findall(r'<a [^>]*?href="([^"]+)"', h)):
        if re.match(r"(https?:|mailto:)", href):
            continue
        file, _, anchor = href.partition("#")
        file = file or f
        if file.startswith("assets/photos/") and os.path.exists(os.path.join(D, file)):   # photo en grand
            continue
        if file not in pages:
            problems.append(f"{f} -> {href} : page absente"); continue
        if anchor and anchor not in ids[file]:
            problems.append(f"{f} -> {href} : ancre absente")
print(f"{len(pages)} pages, {sum(len(v) for v in ids.values())} ancres")

# poids (octets non compressés ; GitHub Pages sert le tout compressé en gzip, environ 5 à 8 fois plus léger)
BUDGET_PAGE, BUDGET_BIG, BIG = 300_000, 1_400_000, {"planches.html"}
for f in pages:
    n = os.path.getsize(os.path.join(D, f))
    if n > (BUDGET_BIG if f in BIG else BUDGET_PAGE):
        problems.append(f"poids : {f} fait {n // 1024} Ko (budget {(BUDGET_BIG if f in BIG else BUDGET_PAGE) // 1024} Ko)")
A = os.path.join(D, "assets")
for f in sorted(os.listdir(A)):
    n = os.path.getsize(os.path.join(A, f))
    lim = 220_000 if f == "search-core.js" else 700_000 if f.startswith("search-") else 120_000 if f.endswith((".css", ".js")) else None
    if lim and n > lim:
        problems.append(f"poids : assets/{f} fait {n // 1024} Ko (budget {lim // 1024} Ko)")

# catégories : chaque cours est rangé dans exactement une catégorie, et chaque catégorie est reliée depuis son domaine
cat_pages = [f for f in pages if f.startswith("categorie-")]
course_pages = {f for f in pages if f.endswith(".html") and not f.startswith(("categorie-", "domaine-", "matiere-", "trame-")) and f not in ("index.html", "comparer.html", "planches.html", "glossaire.html")}
seen = {}
for f in cat_pages:
    for href in set(re.findall(r'<a class="crow" href="([^"#]+)"', pages[f])):
        seen.setdefault(href, []).append(f)
for f in sorted(course_pages):
    n = len(seen.get(f, []))
    if n != 1:
        problems.append(f"catégories : {f} figure dans {n} catégories (attendu : 1)")
for f in cat_pages:
    dom = [d for d in pages if d.startswith("domaine-") and f'href="{f}"' in pages[d]]
    if not dom:
        problems.append(f"catégories : {f} n'est reliée depuis aucune page de domaine")
# matières : chaque domaine est relié depuis la page de sa matière, et chaque matière depuis l'accueil
subj_pages = [f for f in pages if f.startswith("matiere-")]
for f in subj_pages:
    if f'href="{f}"' not in pages["index.html"]:
        problems.append(f"matières : {f} n'est pas reliée depuis l'accueil")
dom_pages = [d for d in pages if d.startswith("domaine-")]
for d in dom_pages:
    if not any(f'href="{d}"' in pages[f] for f in subj_pages):
        problems.append(f"matières : {d} n'est reliée depuis aucune page de matière")
for f in subj_pages:
    tr = f.replace("matiere-", "trame-")
    if tr not in pages or f'href="{tr}"' not in pages[f]:
        problems.append(f"trames : {f} n'est pas reliée à sa trame")
print(f"{len(subj_pages)} matières, {len(dom_pages)} domaines, {len(cat_pages)} catégories, {len(course_pages)} cours")

# photos de DM : fichier présent, crédit et licence affichés
n_photos = 0
for f, h in pages.items():
    for fig in re.findall(r'<figure class="photo".*?</figure>', h, re.S):
        n_photos += 1
        src = re.search(r'<img\b[^>]*?\ssrc="([^"]+)"', fig).group(1)
        if not os.path.exists(os.path.join(D, src)):
            problems.append(f"photos : {f} -> {src} introuvable")
        if not re.search(r"<small>Photo : [^<]+<a href=.*(CC0|CC BY|domaine public)", fig, re.S):
            problems.append(f"photos : {f} -> {src} sans crédit ou licence")
print(f"{n_photos} photos de dispositifs")

# glossaire : les sigles annotés dans les cours existent dans le glossaire
gl_ids = set(re.findall(r'<li class="gl-item" id="(g-[^"]+)"', pages.get("glossaire.html", "")))
used = set()
for h in pages.values():
    used |= set(re.findall(r'<abbr class="gl"[^>]*data-g="([^"]+)"', h))
for g in sorted(used):
    if "g-" + g not in gl_ids:
        problems.append(f"glossaire : l'infobulle « {g} » n'a pas d'entrée dans glossaire.html")
gl_js = open(os.path.join(A, "glossaire.js"), encoding="utf-8").read()
for g in sorted(used):
    if f'"{g}":' not in gl_js:
        problems.append(f"glossaire : « {g} » absent de assets/glossaire.js")
print(f"{len(gl_ids)} entrées de glossaire, {len(used)} sigles annotés dans les cours")

from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or next((c for c in ("/opt/pw-browsers/chromium",) if os.path.exists(c)), None), args=["--no-sandbox"])
    errs, over = [], {}
    pg = b.new_page(viewport={"width": 1200, "height": 900})
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("requestfailed", lambda r: errs.append(f"fichier introuvable : {r.url.rsplit('/', 1)[-1]}"))
    m = b.new_page(viewport={"width": 390, "height": 800})
    for f in sorted(pages):
        pg.goto("file://" + os.path.join(D, f)); pg.wait_for_timeout(60)
        m.goto("file://" + os.path.join(D, f)); m.wait_for_timeout(40)
        w = m.evaluate("document.documentElement.scrollWidth")
        if w > 392: over[f] = w
    # recherche (palette #search : ouverture par « / », saisie dans #q, résultats dans #sr)
    def ask(page, text, wait="#sr a"):
        page.fill("#q", text)
        page.wait_for_function("document.querySelector('#search').getAttribute('aria-busy') !== 'true'", timeout=8000)
        page.wait_for_timeout(150)
        return page.inner_text("#sr")
    pg.goto("file://" + os.path.join(D, "index.html")); pg.wait_for_timeout(200)
    pg.keyboard.press("/"); pg.wait_for_selector("#q", state="visible", timeout=3000)
    t = ask(pg, "tubulure")
    if pg.locator("#sr a").count() == 0: problems.append("recherche : aucun résultat pour « tubulure »")
    t = ask(pg, "stérilisaton")
    if "corrigée" not in t or pg.locator("#sr a").count() == 0: problems.append("recherche : faute de frappe « stérilisaton » non corrigée")
    t = ask(pg, "reglement 2017/745")
    if "Medical Device Regulation" not in t: problems.append("recherche : le synonyme « règlement 2017/745 » ne mène pas à l'entrée MDR du glossaire")
    t = ask(pg, "dispositif medical implantable")
    if "DMI" not in t: problems.append("recherche : la forme longue de « DMI » ne retrouve pas le glossaire")
    t = ask(pg, "rythmologie")
    if "CATÉGORIES" not in t.upper() or pg.locator("#sr a[href^='categorie-']").count() == 0: problems.append("recherche : « rythmologie » ne propose pas la catégorie")
    t = ask(pg, "xqzvbn")
    if "Aucun résultat" not in t: problems.append("recherche : requête absurde sans message « Aucun résultat »")
    pg.fill("#q", "matériovigilance")
    pg.click("#sf .chip[data-g=reg]")
    t = ask(pg, "matériovigilance")
    if pg.locator("#sr a.g-hop, #sr a.g-coeur").count(): problems.append("recherche : le filtre de domaine laisse passer d'autres domaines")
    pg.click("#sf .chip[data-g=all]")
    t = ask(pg, "tubulure")
    first = pg.locator("#sr a[href$='.html'], #sr a[href*='.html#']").first.get_attribute("href")
    pg.locator("#sr a[href*='.html']").first.click(); pg.wait_for_timeout(300)
    if not pg.url.split("/")[-1].startswith(first.split("#")[0]): problems.append(f"recherche : le clic mène à {pg.url}, attendu {first}")
    # glossaire : filtre texte et ancre
    pg.goto("file://" + os.path.join(D, "glossaire.html")); pg.wait_for_timeout(150)
    total = pg.locator(".gl-item").count()
    pg.fill("#glq", "charriere"); pg.wait_for_timeout(100)
    vis = pg.locator(".gl-item:visible").count()
    if not (0 < vis < total): problems.append(f"glossaire : le filtre « charriere » affiche {vis} entrées sur {total}")
    # infobulle d'un sigle dans un cours
    pg.goto("file://" + os.path.join(D, "sutures.html")); pg.wait_for_timeout(150)
    ab = pg.locator("abbr.gl").first
    ab.scroll_into_view_if_needed(); ab.hover(); pg.wait_for_selector(".gltip:visible", timeout=3000)
    if "glossaire.html#g-" not in pg.locator(".gltip a").get_attribute("href"): problems.append("infobulle : lien vers le glossaire absent")
    # fraîcheur : date simulée à +300 jours -> badge, bandeau, section de l'accueil
    old = b.new_page(viewport={"width": 1200, "height": 900}); old.on("pageerror", lambda e: errs.append(str(e)))
    old.add_init_script("(function(){var R=Date,off=300*864e5;Date=class extends R{constructor(...a){if(a.length)super(...a);else super(R.now()+off)}static now(){return R.now()+off}}})()")
    old.goto("file://" + os.path.join(D, "sutures.html")); old.wait_for_timeout(200)
    if not old.locator("#fresh").is_visible() or old.locator(".badge-stale").count() == 0: problems.append("fraîcheur : pas de bandeau « à revérifier » pour un cours ancien")
    old.goto("file://" + os.path.join(D, "index.html")); old.wait_for_timeout(200)
    if not old.locator("#stale").is_visible() or old.locator("#stale-list li").count() == 0: problems.append("fraîcheur : la section « À revérifier » de l'accueil reste vide")
    pg.goto("file://" + os.path.join(D, "sutures.html")); pg.wait_for_timeout(150)
    if pg.locator("#fresh").is_visible(): problems.append("fraîcheur : bandeau affiché sur un cours à jour")
    # trame : le bouton « Copier » annonce un résultat
    pg.goto("file://" + os.path.join(D, "trame-medicaments.html")); pg.locator("[data-copy]").click(); pg.wait_for_timeout(200)
    if "Copier" in pg.locator("[data-copy]").inner_text(): problems.append("trame : le bouton « Copier la trame » ne répond pas")
    # thème sombre : bascule sans erreur
    pg.goto("file://" + os.path.join(D, "index.html")); pg.wait_for_timeout(100)
    t0 = pg.evaluate("document.documentElement.dataset.theme")
    pg.locator("[data-theme-toggle]").first.click()
    if pg.evaluate("document.documentElement.dataset.theme") == t0: problems.append("thème : la bascule n'a aucun effet")
    b.close()
for name, v in (("erreurs JS", errs), ("débordement mobile", [f"{k}: {w}px" for k, w in over.items()])):
    problems += [f"{name} : {x}" for x in v]
print("PROBLÈMES :\n  " + "\n  ".join(problems) if problems else "OK : aucun problème détecté")
sys.exit(1 if problems else 0)
