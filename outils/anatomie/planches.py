#!/usr/bin/env python3
"""Fabrique les planches d'anatomie : rendu 3D (Z-Anatomy) + légendes françaises en SVG.
Usage : python3 planches.py <données> <three> [id ...]   (voir LISEZMOI.md)
Les ancres des légendes sont calculées sur les pixels réellement visibles de chaque structure :
une légende ne peut donc pas pointer sur la mauvaise structure ; une structure cachée est signalée."""
import base64, html, json, os, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
SS = 2           # suréchantillonnage du rendu
W, M = 760, 24   # largeur du schéma, marge
CREDIT = "Modèle 3D : Z-Anatomy, d’après BodyParts3D (DBCLS), adapté. CC BY-SA 4.0."

def expand(manifest, pats):
    """motifs → identifiants. « nom » = exact (sans le système, côté gauche par défaut) ; /regex/ = recherche."""
    out = []
    for p in pats:
        if p.startswith("/"):
            r = re.compile(p.strip("/")); hit = [i for i in manifest if r.search(i)]
        else:
            hit = [i for i in manifest if i.split(".", 1)[1] in (p, p + "_l")] if not p.endswith("_r") else [i for i in manifest if i.split(".", 1)[1] == p]
        if not hit: raise SystemExit(f"aucune structure pour « {p} »")
        out += [h for h in hit if h not in out]
    return out

def compose(img, ids, z, w, h, px):
    """contours + ombrage de creux (carte de profondeur), fond transparent"""
    a = np.asarray(img).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3:] / 255
    mask = ids > 0
    zz = np.where(mask, z, np.nan)
    f = np.where(mask, z, 0)
    occ = np.zeros_like(f)
    for s, g in ((4 * SS, 900), (14 * SS, 380)):
        n = nd.gaussian_filter(mask.astype(np.float32), s); m = nd.gaussian_filter(f, s) / np.maximum(n, 1e-3)
        occ += np.clip((f - m) * g / 16, 0, .22)
    occ = np.where(mask, np.clip(occ, 0, .34), 0)
    rgb = rgb * (1 - occ[..., None])
    e = np.zeros((h, w), bool)
    dz = np.abs(np.diff(f, axis=0, prepend=f[:1])) + np.abs(np.diff(f, axis=1, prepend=f[:, :1]))
    e[1:] |= ids[1:] != ids[:-1]; e[:, 1:] |= ids[:, 1:] != ids[:, :-1]; e |= (dz > max(.0025, 9 * px)) & mask
    ed = np.clip(nd.gaussian_filter(e.astype(np.float32), .7 * SS / 2) * 1.25, 0, .8)[..., None]
    line = np.array([52, 58, 72], np.float32)
    # le contour doit rester visible sur le bord extérieur (alpha)
    al2 = np.maximum(al, ed)
    rgb = np.where(al > 0, rgb, line) * (1 - ed) + line * ed
    return Image.fromarray(np.concatenate([rgb, al2 * 255], -1).clip(0, 255).astype(np.uint8), "RGBA")

def anchor(ids, keys, bias):
    m = np.isin(ids, keys)
    if m.sum() < 14: return None
    d = nd.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]
    lim = min(d.max(), 7 * SS) * (.8 if bias is None else .3)
    ys, xs = np.nonzero(d >= lim)
    if bias is None: tx, ty = xs.mean(), ys.mean()
    else: tx, ty = bias[0] * SS, bias[1] * SS
    i = np.argmin((xs - tx) ** 2 + (ys - ty) ** 2)
    return xs[i] / SS, ys[i] / SS, int(m.sum())

def spread(items, top, bot):
    """place les blocs de texte d'une colonne sans chevauchement, au plus près de leur ancre"""
    items.sort(key=lambda t: t["ay"])
    y = top
    for t in items:
        t["y"] = max(y, t["ay"] - t["h"] / 2); y = t["y"] + t["h"] + 7
    y = bot
    for t in reversed(items):
        t["y"] = min(t["y"], y - t["h"]); y = t["y"] - 7
    return items and items[0]["y"] < top - 1

ARIAL = None
def tw(s, size, bold=False):
    global ARIAL
    from PIL import ImageFont
    key = ("DejaVuSans-Bold" if bold else "DejaVuSans")
    f = ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/{key}.ttf", 100)
    return f.getlength(s) * size / 100 * .90   # Plex Sans est environ 12 % plus étroite

def wrap(s, size, maxw, bold=False):
    out, cur = [], ""
    for word in s.split(" "):
        t = (cur + " " + word).strip()
        if cur and tw(t, size, bold) > maxw: out.append(cur); cur = word
        else: cur = t
    return out + [cur]

def svg(sp, meta, ids, href):
    iw, ih = sp["w"], sp["h"]; x0 = sp.get("x0", (W - iw) / 2); esc = lambda s: html.escape(s, quote=False)
    T = wrap(sp["title"], 15, W - 2 * M, True); y0 = 34 + 19 * (len(T) - 1) + 18
    name = {v: int(k) for k, v in meta["ids"].items()}
    cols, bad, inner = {"l": [], "r": []}, [], []
    for lab in sp["labels"]:
        keys = [name[i] for i in lab["ids"] if i in name]
        an = anchor(ids[0], keys, lab.get("at")) or anchor(ids[1], keys, lab.get("at"))
        if not an: bad.append(lab["t"]); continue
        ax, ay, n = an
        side = lab.get("side") or ("l" if ax < iw / 2 else "r")
        colw = (x0 - M - 14) if side == "l" else (W - M - x0 - iw - 14)
        colw = max(colw, 110)
        t = wrap(lab["t"], 13, colw, True); s = wrap(lab["s"], 11.5, colw) if lab.get("s") else []
        cols[side].append(dict(t=t, s=s, h=16 * len(t) + 14.5 * len(s), ax=ax + x0, ay=ay + y0, hot=lab.get("hot")))
    o = []
    for i, l in enumerate(T): o.append(f'<text x="{M}" y="{34 + 19 * i}" font-size="15" font-weight="600" fill="var(--cds-text-primary)">{esc(l)}</text>')
    o.append(f'<image href="{href}" x="{x0:g}" y="{y0}" width="{iw}" height="{ih}"/>')
    need = max([sum(t["h"] + 7 for t in c) for c in cols.values()] + [0])
    for side, c in cols.items():
        if spread(c, y0, y0 + max(ih, need)): bad.append(f"colonne {side} trop pleine")
        for t in c:
            left = side == "l"; tx = M if left else W - M
            wmax = max([tw(l, 13, True) for l in t["t"]] + [tw(l, 11.5) for l in t["s"]] + [0])
            tx = M if left else W - M - wmax
            tx = M if left else max(x0 + iw + 14, 0) if x0 + iw + 14 + wmax <= W - M else W - M - wmax
            ly = t["y"] + 9
            sx = (M + tw(t["t"][0], 13, True) + 6) if left else tx - 6
            col = "var(--cds-chart-categorical-1)" if t["hot"] else "var(--cds-text-secondary)"
            o.append(f'<line x1="{sx:.1f}" y1="{ly:.1f}" x2="{t["ax"]:.1f}" y2="{t["ay"]:.1f}" stroke="{col}" stroke-width="1"/>')
            o.append(f'<circle cx="{t["ax"]:.1f}" cy="{t["ay"]:.1f}" r="2.6" fill="{col}" stroke="var(--surface)" stroke-width="1"/>')
            y = t["y"] + 13
            for l in t["t"]:
                o.append(f'<text x="{tx:.1f}" y="{y:.1f}" font-weight="600" fill="{"var(--cds-chart-categorical-1)" if t["hot"] else "var(--cds-text-primary)"}">{esc(l)}</text>'); y += 16
            y -= 1.5
            for l in t["s"]:
                o.append(f'<text x="{tx:.1f}" y="{y:.1f}" font-size="11.5" fill="var(--cds-text-secondary)">{esc(l)}</text>'); y += 14.5
    H = y0 + max(ih, need) + 20
    for l in wrap(sp["note"], 11.5, W - 2 * M) if sp.get("note") else []:
        o.append(f'<text x="{M}" y="{H:g}" font-size="11.5" fill="var(--cds-text-secondary)">{esc(l)}</text>'); H += 16
    o.append(f'<text x="{M}" y="{H + 2:g}" font-size="10.5" fill="var(--cds-text-secondary)">{esc(sp.get("credit", CREDIT))}</text>')
    H += 16
    return (f'<svg viewBox="0 0 {W} {H:g}" role="img" aria-label="{html.escape(sp["title"])}" font-size="13" xmlns="http://www.w3.org/2000/svg">'
            + "\n".join(o) + "</svg>\n"), bad

def main():
    data, three, only = sys.argv[1], sys.argv[2], sys.argv[3:]
    man = [s["id"] for s in json.load(open(f"{data}/manifest.json"))["structures"] if s.get("meshes")]
    from specs import PLANCHES
    todo = [p for p in PLANCHES if not only or p["id"] in only]
    tmp = os.environ.get("ANAT_TMP") or tempfile.mkdtemp(); js = []
    for p in todo:
        parts = [dict(q, ids=expand(man, q["ids"])) for q in p["parts"]]
        seen = set()
        for q in reversed(parts):   # une structure redéfinie plus loin (autre couleur) l'emporte
            q["ids"] = [i for i in q["ids"] if i not in seen]; seen |= set(q["ids"])
        s = {k: p[k] for k in ("id", "dir", "up", "roll", "zoom", "shift", "clip", "box") if k in p}
        s.update(w=p["w"] * SS, h=p["h"] * SS, parts=parts)
        if "fit" in p: s["fit"] = expand(man, p["fit"])
        for l in p["labels"]: l["ids"] = expand(man, l["ids"])
        js.append(s)
    json.dump(js, open(f"{tmp}/specs.json", "w"))
    r = subprocess.run(["node", f"{HERE}/rendu.js", data, three, f"{tmp}/specs.json", tmp], capture_output=True, text=True); print(r.stdout[-3000:], r.stderr[-800:])
    os.makedirs(f"{ROOT}/assets/anatomie", exist_ok=True)
    for p in todo:
        f = f"{tmp}/{p['id']}"
        if not os.path.exists(f + ".meta"): continue
        meta = json.load(open(f + ".meta")); w, h = meta["w"], meta["h"]
        raw = np.fromfile(f + ".id", np.uint8).reshape(h, w, 4)[::-1].astype(int); ids, ids2 = raw[..., 0] + 256 * raw[..., 1], raw[..., 2] + 256 * raw[..., 3]
        z = np.fromfile(f + ".z", np.float32).reshape(h, w)[::-1] * 8
        im = compose(Image.open(f + ".png").convert("RGBA"), ids, z, w, h, meta["mm"] / w / 1000)
        im.save(f"{ROOT}/assets/anatomie/{p['id']}.webp", quality=80, method=6, alpha_quality=80)
        s, bad = svg(p, meta, (ids, ids2), f"assets/anatomie/{p['id']}.webp")
        open(f"{ROOT}/kit/svg/{p['id']}.svg", "w", encoding="utf-8").write(s)
        print(p["id"], os.path.getsize(f"{ROOT}/assets/anatomie/{p['id']}.webp") // 1024, "Ko", ("CACHÉ/PB : " + " ; ".join(bad)) if bad else "")
if __name__ == "__main__": main()
