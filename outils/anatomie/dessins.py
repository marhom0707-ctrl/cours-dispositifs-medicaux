#!/usr/bin/env python3
"""Planches dessinées à la main (SVG) : ce que le modèle 3D, masculin et sans peau détaillée, ne montre pas.
Usage : python3 dessins.py"""
import html, os
from planches import tw, wrap, spread, W, M, ROOT
P1, S2, AX = "var(--cds-text-primary)", "var(--cds-text-secondary)", "#3a4152"
HOT = "var(--cds-chart-categorical-1)"
CREDIT = "Dessin original, schématique et sans échelle."

def planche(id, title, art, labels, h, x0=185, x1=575, note=None, haut=0):
    """art : SVG dessiné dans la zone x0..x1 ; labels : (x, y, côté, titre, sous-titre, accent)"""
    e = lambda s: html.escape(s, quote=False); T = wrap(title, 15, W - 2 * M, True); dy = 19 * (len(T) - 1) - haut
    o = [f'<text x="{M}" y="{34 + 19 * i}" font-size="15" font-weight="600" fill="{P1}">{e(l)}</text>' for i, l in enumerate(T)]
    o.append(f'<g transform="translate(0 {dy})">{art}</g>')
    cols = {"l": [], "r": []}
    for x, y, side, t, s, *hot in labels:
        cw = x0 - M - 12 if side == "l" else W - M - x1 - 6
        tt = wrap(t, 13, cw, True); ss = wrap(s, 11.5, cw) if s else []
        cols[side].append(dict(t=tt, s=ss, h=16 * len(tt) + 14.5 * len(ss), ax=x, ay=y + dy, hot=bool(hot)))
    for side, c in cols.items():
        if spread(c, 52 + dy + haut, h + dy): print(id, "colonne", side, "trop pleine")
        for t in c:
            tx = M if side == "l" else x1 + 6; col = HOT if t["hot"] else S2; ly = t["y"] + 9
            sx = M + tw(t["t"][0], 13, True) + 6 if side == "l" else tx - 6
            o.append(f'<line x1="{sx:.1f}" y1="{ly:.1f}" x2="{t["ax"]}" y2="{t["ay"]}" stroke="{col}"/><circle cx="{t["ax"]}" cy="{t["ay"]}" r="2.6" fill="{col}" stroke="var(--surface)"/>')
            y = t["y"] + 13
            for l in t["t"]: o.append(f'<text x="{tx}" y="{y:.1f}" font-weight="600" fill="{HOT if t["hot"] else P1}">{e(l)}</text>'); y += 16
            y -= 1.5
            for l in t["s"]: o.append(f'<text x="{tx}" y="{y:.1f}" font-size="11.5" fill="{S2}">{e(l)}</text>'); y += 14.5
    y = h + dy + 22
    for l in wrap(note, 11.5, W - 2 * M) if note else []: o.append(f'<text x="{M}" y="{y}" font-size="11.5" fill="{S2}">{e(l)}</text>'); y += 16
    o.append(f'<text x="{M}" y="{y + 2}" font-size="10.5" fill="{S2}">{CREDIT}</text>')
    open(f"{ROOT}/kit/svg/{id}.svg", "w", encoding="utf-8").write(f'<svg viewBox="0 0 {W} {y + 16}" role="img" aria-label="{html.escape(title)}" font-size="13" xmlns="http://www.w3.org/2000/svg">' + "\n".join(o) + "</svg>\n")

def f(d, fill, sw=1.2, **k): return f'<path d="{d}" fill="{fill}" stroke="{AX}" stroke-width="{sw}" stroke-linejoin="round"' + "".join(f' {a.replace("_", "-")}="{v}"' for a, v in k.items()) + "/>"
def tube(d, c, w, lum=None, lw=0):
    s = f'<path d="{d}" fill="none" stroke="{AX}" stroke-width="{w + 2.4}" stroke-linecap="round"/><path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'
    return s + (f'<path d="{d}" fill="none" stroke="{lum}" stroke-width="{lw}" stroke-linecap="round"/>' if lum else "")
def ell(x, y, rx, ry, c, r=0): return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}" stroke="{AX}" stroke-width="1.2" transform="rotate({r} {x} {y})"/>'
OSC, PEAUC, GRAS = "#efe6cf", "#e9c3a8", "#f3dc9c"

# ---------- bassin féminin ----------
art = (f("M 205 60 C 188 140 186 250 192 318 C 200 380 240 428 296 452 L 338 462 L 392 462 L 446 466 C 500 470 560 440 574 380 L 574 60 Z", "#f6e3d6", 1)
  + f("M 418 60 L 470 60 C 478 72 480 80 478 88 L 424 96 C 416 84 414 72 418 60 Z", OSC)
  + f("M 424 104 L 478 94 C 532 128 558 208 540 296 C 534 330 516 356 492 372 L 482 364 C 498 344 508 322 510 292 C 516 214 480 146 424 104 Z", OSC)
  + tube("M 452 166 C 486 204 494 256 484 306 C 476 344 446 352 442 384 C 440 410 446 432 448 458", "#c98a76", 30, "#8f5548", 7)
  + tube("M 412 326 C 404 372 386 420 372 458", "#e09aa6", 15, "#a85a6b", 3)
  + f("M 424 330 C 410 342 394 334 388 316 C 356 306 304 306 280 272 C 262 240 288 200 326 206 C 370 212 402 252 410 288 C 424 296 432 316 424 330 Z", "#d77f8c")
  + '<path d="M 410 326 C 398 296 362 268 322 246" fill="none" stroke="#8f3b4b" stroke-width="5" stroke-linecap="round"/>'
  + tube("M 318 208 C 326 182 352 172 378 180", "#e0a3ab", 6) + ell(388, 196, 17, 10, "#efd3c0", 20)
  + f("M 254 322 C 264 296 330 306 372 326 C 372 356 338 384 304 386 C 272 382 248 352 254 322 Z", "#e6c35c") + f("M 270 330 C 284 316 330 322 358 336 C 350 354 326 370 306 372 C 286 368 268 350 270 330 Z", "#f6e6ae", .8)
  + tube("M 306 384 C 312 410 320 436 324 460", "#e0a94a", 9, "#8a6420", 2.5)
  + ell(226, 350, 17, 36, OSC, -28)
  + f("M 392 462 C 396 440 402 420 416 402 C 424 424 428 444 428 464 Z", "#b9564e")
  + '<path d="M 200 288 C 226 300 250 300 268 304 C 262 262 262 190 326 196 C 380 202 410 244 420 284 C 436 316 446 330 452 326 C 462 316 460 262 440 196" fill="none" stroke="#5f7fc0" stroke-width="1.6" stroke-dasharray="5 4"/>'
  + '<path d="M 304 428 C 312 438 324 436 330 424" fill="none" stroke="#0a6c8f" stroke-width="4" stroke-linecap="round"/>')
planche("gynecologie_w5", "Le bassin féminin en coupe : vessie, utérus et rectum tiennent sur le même plancher", art, [
  (226, 350, "l", "Symphyse pubienne", None), (285, 350, "l", "Vessie", "sa descente : cystocèle", 1), (309, 402, "l", "Urètre", "environ 4 cm"), (308, 431, "l", "Bandelette sous-urétrale", "sous l’urètre moyen, sans tension", 1),
  (330, 280, "l", "Utérus", "basculé en avant, sur la vessie"), (386, 194, "l", "Ovaire et trompe", None), (270, 210, "l", "Péritoine", "en tirets"),
  (426, 100, "r", "Promontoire", "point de fixation de la promontofixation", 1), (530, 220, "r", "Sacrum", None), (488, 262, "r", "Rectum", "sa poussée vers l’avant : rectocèle"), (418, 322, "r", "Col de l’utérus", None), (452, 324, "r", "Cul-de-sac de Douglas", "point le plus bas du péritoine"), (398, 390, "r", "Vagin", "loge le pessaire", 1), (414, 440, "r", "Périnée", "plancher pelvien")],
  470, note="Coupe sagittale, le ventre est à gauche.")

# ---------- sein ----------
ribs = "".join(ell(520, y, 13, 21, OSC, 12) for y in (92, 162, 232, 302, 372, 442))
lob = "".join(tube(f"M 244 {268 + (i - 3) * 3} C 290 {262 + (i - 3) * 12} 320 {262 + (i - 3) * 26} 372 {262 + (i - 3) * 33}", "#f0cfd4", 3) for i in range(7))
aci = "".join("".join(ell(x, y, 9, 8, "#d98a98") for x, y in ((376, 262 + (i - 3) * 33), (392, 254 + (i - 3) * 33), (394, 270 + (i - 3) * 33), (408, 262 + (i - 3) * 33))) for i in range(7))
art = (f("M 440 60 C 420 110 330 170 262 236 C 246 244 238 252 232 262 L 224 264 C 219 268 219 274 224 278 L 232 280 C 238 300 252 326 280 350 C 330 392 410 404 446 408 L 470 466 L 574 466 L 574 60 Z", PEAUC, 1.4)
  + f("M 448 66 C 428 118 338 178 270 242 C 252 252 246 262 244 270 C 248 292 262 318 288 340 C 334 380 412 394 452 398 L 456 398 L 456 66 Z", GRAS, .8)
  + lob + aci
  + f("M 456 66 C 470 160 470 300 462 392 C 474 400 480 402 486 398 C 498 300 498 160 486 62 Z", "#c0665c") + f("M 488 100 C 502 130 504 190 498 240 C 494 200 490 140 488 100 Z", "#a9443e")
  + ribs + '<path d="M 540 60 L 540 466" stroke="#7f9fc4" stroke-width="3"/>'
  + '<path d="M 452 92 C 462 170 462 300 454 388" fill="none" stroke="#0a6c8f" stroke-width="2.2" stroke-dasharray="6 4"/><path d="M 499 262 C 498 310 494 350 488 392" fill="none" stroke="#8d5bb0" stroke-width="2.2" stroke-dasharray="6 4"/>')
planche("mammaires_w4", "Le sein en coupe : l’implant se place devant ou derrière le muscle grand pectoral", art, [
  (226, 271, "l", "Mamelon et aréole", None), (300, 268, "l", "Canaux galactophores", "convergent vers le mamelon"), (376, 195, "l", "Lobules", "produisent le lait"), (330, 210, "l", "Tissu graisseux", None), (300, 356, "l", "Peau", None), (438, 403, "l", "Sillon sous-mammaire", "voie d’abord fréquente", 1),
  (457, 150, "r", "Plan devant le muscle", "implant rétroglandulaire ou prépectoral (tirets bleus)", 1), (478, 200, "r", "Muscle grand pectoral", None), (496, 160, "r", "Muscle petit pectoral", None), (497, 320, "r", "Plan derrière le muscle", "implant rétropectoral (tirets violets)", 1), (520, 372, "r", "Côte", None), (540, 420, "r", "Plèvre", "à ne pas ouvrir")],
  466, note="Coupe sagittale, l’avant est à gauche.")

# ---------- peau ----------
def peau(id, title, labels, extra="", note=None):
    ep = "M 190 92 C 215 82 235 100 260 90 C 290 80 310 100 340 90 C 370 80 395 100 425 90 C 455 82 480 100 510 90 C 535 82 555 96 570 90"
    jn = "C 555 140 545 122 535 138 C 525 122 515 122 505 138 C 495 122 485 122 475 138 C 465 122 455 122 445 138 C 435 122 425 122 415 138 C 405 122 395 122 385 138 C 375 122 365 122 355 138 C 345 122 335 122 325 138 C 315 122 305 122 295 138 C 285 122 275 122 265 138 C 255 122 245 122 235 138 C 225 122 210 122 190 132"
    gr = "".join(ell(x, y, 21, 19, GRAS) for y, xs in ((312, range(212, 560, 42)), (345, range(233, 560, 42)), (378, range(212, 560, 42))) for x in xs)
    a = (f('<g>') if False else "") + (f"<path d='M 190 120 L 570 120 L 570 290 L 190 290 Z' fill='#f0b9ab'/>" + f"<path d='M 190 288 L 570 288 L 570 400 L 190 400 Z' fill='#f7e7bd'/>" + gr
      + f"<path d='M 190 398 L 570 398 L 570 410 L 190 410 Z' fill='#e9e4d6' stroke='{AX}' stroke-width='1'/>" + f"<path d='M 190 410 L 570 410 L 570 466 L 190 466 Z' fill='#c0665c'/>" + "".join(f"<path d='M 190 {y} C 300 {y-6} 460 {y+6} 570 {y}' stroke='#8f3b36' fill='none'/>" for y in (424, 438, 452))
      + f(ep + " L 570 134 " + jn + " Z", "#d98f77") + f"<path d='{ep}' fill='none' stroke='#f3dcc0' stroke-width='5'/>"
      + "<path d='M 190 288 C 300 280 460 296 570 288' stroke='#3a4152' fill='none'/>"
      + "<path d='M 190 276 C 300 268 460 284 570 276' stroke='#d2302c' stroke-width='4' fill='none'/><path d='M 190 266 C 300 258 460 274 570 266' stroke='#3f6fb5' stroke-width='4' fill='none'/>"
      + "".join(f"<path d='M {x} 272 C {x-6} 220 {x+8} 190 {x} 142' stroke='#d2302c' stroke-width='1.8' fill='none'/><path d='M {x+6} 264 C {x+2} 220 {x+14} 190 {x} 142' stroke='#3f6fb5' stroke-width='1.8' fill='none'/>" for x in (235, 295, 415, 475, 535))
      + tube("M 352 64 L 366 318", "#7a5230", 4) + f("M 344 92 C 350 180 350 260 354 306 C 350 330 386 330 380 304 C 372 250 366 170 362 92 L 356 92 L 368 306 L 364 306 L 350 92 Z", "#c98a5c") + ell(340, 176, 13, 19, "#f3dc7a", 15) + ell(342, 200, 9, 12, "#f3dc7a", 0)
      + tube("M 505 90 C 498 130 512 170 505 210 C 502 232 490 250 500 262 C 512 270 520 254 508 250 C 494 246 486 262 498 272", "#8fb8d6", 4)
      + f"<path d='M 446 440 C 446 340 440 220 448 150 M 445 250 C 436 220 432 190 436 146' stroke='#e0b030' stroke-width='3' fill='none'/>")
    planche(id, title, a + extra, labels, 466, note=note)
peau("pansements_w3", "La peau en trois couches : la profondeur de la plaie guide le choix du pansement", [
  (215, 106, "l", "Épiderme", "escarre de stade 1, brûlure du 1er degré"), (215, 170, "l", "Derme", "escarre de stade 2, brûlure du 2e degré", 1), (212, 345, "l", "Hypoderme", "escarre de stade 3 : plaie à combler", 1), (240, 404, "l", "Fascia (aponévrose)", None), (240, 445, "l", "Muscle", "puis tendon et os : escarre de stade 4", 1),
  (353, 78, "r", "Poil et follicule", "réserve de cellules pour réépidermiser"), (340, 176, "l", "Glande sébacée", None), (506, 190, "r", "Glande sudorale", None), (535, 170, "r", "Capillaires du derme", None), (447, 330, "r", "Nerf", None), (550, 277, "r", "Artériole et veinule", None)], note="Coupe schématique de peau poilue.")
peau("sutures_w4", "La paroi se referme plan par plan : à chaque couche sa suture", [
  (215, 106, "l", "Épiderme", "colle, points séparés, agrafes"), (215, 170, "l", "Derme", "surjet intradermique, monofilament", 1), (212, 345, "l", "Hypoderme", "quelques points résorbables si épais"), (240, 404, "l", "Fascia (aponévrose)", "le plan solide : résorption lente", 1), (240, 445, "l", "Muscle", "rapproché, peu suturé"),
  (353, 78, "r", "Poil et follicule", None), (506, 190, "r", "Glande sudorale", None), (550, 277, "r", "Artériole et veinule", "ligature, clip ou coagulation"), (447, 330, "r", "Nerf", None)], note="Coupe schématique de peau et des plans sous-jacents.")

# ---------- canal carpien ----------
T1, T2, SY = "#e9dcc0", "#d5c39a", "#d6e7ef"
art = (f("M 200 250 C 196 160 280 122 380 124 C 490 124 566 170 564 256 C 566 350 510 420 380 420 C 250 420 200 350 200 250 Z", "#f3d9c8", 1.4)
  + ell(268, 176, 48, 26, "#c0665c", -22) + ell(492, 182, 46, 24, "#c0665c", 22)
  + f("M 246 236 C 232 262 236 316 264 326 C 292 330 306 308 300 284 C 292 262 272 250 264 234 Z", OSC) + f("M 296 316 C 304 298 334 302 340 320 C 344 350 330 366 312 362 C 294 356 288 336 296 316 Z", OSC)
  + f("M 346 322 C 362 306 402 308 412 326 C 418 360 404 384 378 384 C 352 382 338 352 346 322 Z", OSC) + f("M 420 322 C 440 306 466 300 474 280 C 476 262 472 246 478 236 C 494 232 502 250 500 270 C 506 310 498 352 470 362 C 440 368 416 350 420 322 Z", OSC)
  + f("M 298 268 C 306 244 440 238 466 256 C 474 280 462 298 440 304 C 400 316 330 312 306 300 C 296 292 294 280 298 268 Z", SY, .9)
  + f("M 246 238 C 300 212 420 206 482 236 L 480 250 C 420 224 306 228 262 250 Z", "#d9772b")
  + ell(266, 262, 9, 8, "#c9a227")
  + ell(330, 251, 17, 8, "#f0c23b", -6) + ell(312, 281, 10, 9, "#7fc0a2")
  + "".join(ell(x, y, 10, 8, T1) for x, y in ((372, 256), (398, 256), (358, 274), (420, 270))) + "".join(ell(x, y, 11, 8, T2) for x, y in ((348, 295), (374, 296), (400, 295), (427, 291)))
  + ell(444, 214, 8, 8, ART := "#d2302c") + ell(464, 219, 9, 7, "#f0c23b"))
planche("instruments-coupe_w2", "Le canal carpien en coupe : des os sur trois côtés, un ligament pour toit", art, [
  (330, 226, "l", "Rétinaculum des fléchisseurs", "le ligament que coupe le couteau", 1), (328, 251, "l", "Nerf médian", "juste sous le ligament : à protéger", 1), (312, 281, "l", "Long fléchisseur du pouce", None), (266, 262, "l", "Fléchisseur radial du carpe", "dans sa propre gaine"), (258, 300, "l", "Trapèze", None), (316, 340, "l", "Trapézoïde", None), (268, 172, "l", "Muscles du pouce", "éminence thénar"),
  (398, 256, "r", "Quatre fléchisseurs superficiels", None), (427, 291, "r", "Quatre fléchisseurs profonds", None), (444, 214, "r", "Artère ulnaire", None), (464, 219, "r", "Nerf ulnaire", "hors du canal, dans la loge de Guyon"), (486, 262, "r", "Crochet de l’hamatum", None), (380, 350, "r", "Capitatum", None)],
  424, note="Coupe horizontale du poignet, paume en haut, pouce à gauche.", haut=62)
