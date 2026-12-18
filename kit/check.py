#!/usr/bin/env python3
"""Contrôles automatiques du site construit. N'affiche que les problèmes.
Usage : python3 check.py <index.html>   (nécessite playwright + chrome)
Vérifie : liens internes cassés, erreurs JS, débordement horizontal sur téléphone (390 px),
textes de schémas qui sortent de leur boîte ou du cadre."""
import sys, json, os
from playwright.sync_api import sync_playwright

PAGE = os.path.abspath(sys.argv[1])
CHROME = next((p for p in ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser") if os.path.exists(p)), None)
JS_LINKS = """()=>{const o=[];document.querySelectorAll('a[href^="#"]').forEach(a=>{const t=a.getAttribute('href').slice(1);
 if(t&&!document.getElementById(t)&&!document.getElementById('view-'+t))o.push(t)});return [...new Set(o)]}"""
JS_SVG = """()=>{const out=[];document.querySelectorAll('figure.schema svg').forEach(svg=>{
 const lab=(svg.getAttribute('aria-label')||'').slice(0,50);const vb=svg.viewBox.baseVal;
 const rects=[...svg.querySelectorAll('rect')].map(r=>({x:+r.getAttribute('x'),y:+r.getAttribute('y'),w:+r.getAttribute('width'),h:+r.getAttribute('height')}));
 svg.querySelectorAll('text').forEach(t=>{if(t.hasAttribute('transform'))return;let bb;try{bb=t.getBBox()}catch(e){return}if(!bb.width)return;
  const right=bb.x+bb.width;let flag='';
  if(right>vb.width+0.5||bb.x<1)flag='hors cadre';
  else{const cx=bb.x+2,cy=bb.y+bb.height/2;
   const host=rects.filter(r=>cx>=r.x&&cx<=r.x+r.w&&cy>=r.y&&cy<=r.y+r.h).sort((a,b)=>a.w*a.h-b.w*b.h)[0];
   if(host&&right>host.x+host.w+2)flag='sort de sa boîte'}
  if(flag)out.push(lab+' | '+flag+' | '+t.textContent.slice(0,60))})});return out}"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
    errs = []
    pg = b.new_page(viewport={"width": 1200, "height": 900})
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + PAGE); pg.wait_for_timeout(600)
    broken = pg.evaluate(JS_LINKS)
    views = pg.evaluate("document.querySelectorAll('[id^=view-]').length")
    # un SVG n'est mesurable que si sa vue est affichée : on ouvre chaque cours
    ids = pg.evaluate("[...document.querySelectorAll('[id^=view-]')].map(e=>e.id.slice(5))")
    svgbad = []
    for i in ids:
        pg.evaluate(f"location.hash='#{i}'"); pg.wait_for_timeout(120)
        svgbad += [f"{i} | {s}" for s in pg.evaluate(JS_SVG)]
    m = b.new_page(viewport={"width": 390, "height": 800})
    m.goto("file://" + PAGE); m.wait_for_timeout(400)
    over = {}
    for i in ids:
        m.evaluate(f"location.hash='#{i}'"); m.wait_for_timeout(100)
        w = m.evaluate("document.documentElement.scrollWidth")
        if w > 392: over[i] = w
    b.close()
print(f"{views} vues")
bad = False
for name, v in (("liens cassés", broken), ("erreurs JS", errs), ("débordement mobile", over), ("textes de schémas qui débordent", sorted(set(svgbad)))):
    if v:
        bad = True
        print(f"PROBLÈME {name} :"); [print("  ", x) for x in (v if isinstance(v, list) else [f"{k}: {w}px" for k, w in v.items()])]
print("OK : aucun problème détecté" if not bad else "")
sys.exit(1 if bad else 0)
