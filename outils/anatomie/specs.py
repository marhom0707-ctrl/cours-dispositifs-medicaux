"""Description des planches d'anatomie. Coordonnées en millimètres : x = gauche du patient, y = haut, z = avant.
P(id du schéma, titre, direction d'où l'on regarde, [(structures, couleur, options)], [(structure, légende, options)], ...)"""
OS, OS2 = "#eadfc6", "#d8c79c"
CART, LIG, MEN = "#a9c9d8", "#cfd8dd", "#6fa8c9"
MUS, MUS2, TEN = "#c0665c", "#a9443e", "#efe6d6"
ART, VEI, NERF = "#d2302c", "#3f6fb5", "#f0c23b"
O1, O2, O3, O4, O5 = "#d9772b", "#8d5bb0", "#3f9a7a", "#c9a227", "#c2527d"
FACE, DOS, LAT, MED = [0, 0, 1], [0, 0, -1], [1, 0, 0], [-1, 0, 0]
PLANCHES = []
def P(id, title, dir, parts, labels, w=430, h=430, **k):
    m = lambda v: [x / 1000 for x in v]
    if "box" in k: k["box"] = [m(k["box"][0]), m(k["box"][1])]
    if "clip" in k: k["clip"] = [dict(n=n, p=m(p)) for n, p in k["clip"]]
    if "shift" in k: k["shift"] = m(k["shift"])
    sp = lambda i: i.split() if isinstance(i, str) else [y for x in i for y in sp(x)]   # texte, liste ou listes imbriquées
    if "fit" in k: k["fit"] = sp(k["fit"])
    PLANCHES.append(dict(id=id, title=title, dir=dir, w=w, h=h, parts=[dict(ids=sp(i), color=c, **(x[0] if x else {})) for i, c, *x in parts],
        labels=[dict(ids=sp(i), t=t, **(x[0] if x else {})) for i, t, *x in labels], **k))
def L(s="", **k): return dict(s=s, **k) if s else k

import importlib, os, pkgutil
for f in sorted(os.listdir(os.path.dirname(os.path.abspath(__file__)))):
    if f.startswith("planches_") and f.endswith(".py"): exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), encoding="utf-8").read())
