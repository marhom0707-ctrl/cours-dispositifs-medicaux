#!/usr/bin/env python3
"""Contrôle du site construit (dist/). N'affiche que les problèmes.
1) liens internes : le fichier cible existe et l'ancre est bien dans la page cible ;
2) navigateur (playwright) : erreurs JS, débordement horizontal sur téléphone, recherche.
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
        if file not in pages:
            problems.append(f"{f} -> {href} : page absente"); continue
        if anchor and anchor not in ids[file]:
            problems.append(f"{f} -> {href} : ancre absente")
print(f"{len(pages)} pages, {sum(len(v) for v in ids.values())} ancres")

from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=next((c for c in ("/opt/pw-browsers/chromium", "/usr/bin/chromium", "/usr/bin/google-chrome") if os.path.exists(c)), None), args=["--no-sandbox"])
    errs, over = [], {}
    pg = b.new_page(viewport={"width": 1200, "height": 900})
    pg.on("pageerror", lambda e: errs.append(str(e)))
    m = b.new_page(viewport={"width": 390, "height": 800})
    for f in sorted(pages):
        pg.goto("file://" + os.path.join(D, f)); pg.wait_for_timeout(60)
        m.goto("file://" + os.path.join(D, f)); m.wait_for_timeout(40)
        w = m.evaluate("document.documentElement.scrollWidth")
        if w > 392: over[f] = w
    # recherche
    pg.goto("file://" + os.path.join(D, "index.html")); pg.wait_for_timeout(200)
    pg.fill("#q", "tubulure"); pg.wait_for_selector("#results li", timeout=5000)
    n = pg.locator("#results li a").count()
    if n == 0: problems.append("recherche : aucun résultat pour « tubulure »")
    first = pg.locator("#results li a").first.get_attribute("href")
    pg.locator("#results li a").first.click(); pg.wait_for_timeout(300)
    if not pg.url.endswith(first): problems.append(f"recherche : le clic mène à {pg.url}, attendu {first}")
    b.close()
for name, v in (("erreurs JS", errs), ("débordement mobile", [f"{k}: {w}px" for k, w in over.items()])):
    problems += [f"{name} : {x}" for x in v]
print("PROBLÈMES :\n  " + "\n  ".join(problems) if problems else "OK : aucun problème détecté")
sys.exit(1 if problems else 0)
