#!/usr/bin/env python3
"""Générateur de schémas SVG pour le site « Cours Dispositifs Médicaux ».

Usage (appelé automatiquement par build.py) : un fichier `svg/<id>_w<k>.json` décrit le schéma ;
s'il existe, il remplace le `.svg` du même nom. Un `.svg` écrit à la main reste possible
(à garder pour les schémas anatomiques ou illustratifs que le générateur ne sait pas faire).

Le générateur fait lui-même le retour à la ligne et la hauteur des boîtes : plus de texte qui déborde.

Format : voir SCHEMAGEN.md. Types : cards, table, timeline, tree, ladder.
"""
import json, math, sys
from xml.sax.saxutils import escape

W, M = 760, 24
CW = W - 2 * M
AX, TP, TS = "var(--cds-chart-axis)", "var(--cds-text-primary)", "var(--cds-text-secondary)"
TINT, ACC, GRID = "var(--cds-chart-reference-tint)", "var(--cds-chart-categorical-1)", "var(--cds-chart-grid)"

NARROW = set("iltfjI.,;:'’!|()[]· /-1")
WIDE = set("mwMW@%—")


def tw(s, size, bold=False):
    """Largeur estimée (prudente) d'un texte."""
    t = 0.0
    for ch in s:
        if ch in NARROW:
            t += 0.32
        elif ch in WIDE:
            t += 0.80
        elif ch.isupper():
            t += 0.64
        elif ch.isdigit():
            t += 0.55
        else:
            t += 0.53
    return t * size * (1.06 if bold else 1.0)


def wrap(s, size, maxw, bold=False):
    out, cur = [], ""
    for w in str(s).split():
        t = (cur + " " + w).strip()
        if cur and tw(t, size, bold) > maxw:
            out.append(cur)
            cur = w
        else:
            cur = t
    if cur:
        out.append(cur)
    return out or [""]


def f(x):
    return ("%.1f" % x).rstrip("0").rstrip(".")


class Svg:
    def __init__(self, sid):
        self.sid, self.b = sid, []

    def text(self, x, y, s, size=11.5, bold=False, fill=TS, anchor=None):
        a = f' text-anchor="{anchor}"' if anchor else ""
        self.b.append(f'<text x="{f(x)}" y="{f(y)}" font-size="{size}" font-weight="{600 if bold else 400}" fill="{fill}"{a}>{escape(str(s))}</text>')

    def rect(self, x, y, w, h, accent=False, style="tint", dashed=False):
        if accent:
            st = f'fill="{ACC}" fill-opacity="0.12" stroke="{ACC}" stroke-width="2"'
        elif style == "plain":
            st = f'fill="none" stroke="{AX}" stroke-width="1.25"'
        else:
            st = f'fill="{TINT}" stroke="{AX}" stroke-width="1.25"'
        d = ' stroke-dasharray="5 4"' if dashed else ""
        self.b.append(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="8" {st}{d}/>')

    def line(self, x1, y1, x2, y2, arrow=False, color=AX, sw=1.5):
        m = f' marker-end="url(#{self.sid}-arr)"' if arrow else ""
        self.b.append(f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{color}" stroke-width="{sw}"{m}/>')

    def path(self, d, arrow=False, color=AX, sw=1.5):
        m = f' marker-end="url(#{self.sid}-arr)"' if arrow else ""
        self.b.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"{m}/>')


# ---------- boîtes avec titre + texte ----------
PAD = 10


def measure_card(w, title, lines, tsize=13, ssize=11.5):
    inner = w - 2 * PAD - 6
    h = PAD
    if title:
        h += 16 * len(wrap(title, tsize, inner, True))
    n = 0
    for ln in lines or []:
        n += len(wrap(ln, ssize, inner))
    if n:
        h += (4 if title else 0) + 15 * n
    return h + PAD - 2


def draw_card(S, x, y, w, h, title, lines, accent=False, style="tint", dashed=False, tsize=13, ssize=11.5):
    S.rect(x, y, w, h, accent, style, dashed)
    inner = w - 2 * PAD - 6
    cy = y + PAD + 11
    if title:
        for ln in wrap(title, tsize, inner, True):
            S.text(x + PAD, cy, ln, tsize, True, ACC if accent else TP)
            cy += 16
        cy += 4 - 2
    else:
        cy -= 0
    for ln in lines or []:
        for l2 in wrap(ln, ssize, inner):
            S.text(x + PAD, cy + (2 if title else 0), l2, ssize, False, TS)
            cy += 15


def as_lines(c):
    v = c.get("lines", c.get("text", []))
    return [v] if isinstance(v, str) else list(v)


# ---------- cards : grille, étapes horizontales (arrows="h") ou verticales (cols=1, arrows="v") ----------
def t_cards(spec, S, y0):
    items = spec["cards"]
    cols = spec.get("cols", min(3, len(items)))
    arrows = spec.get("arrows")
    gap = spec.get("gap", 30 if arrows == "h" else 16)
    rowgap = spec.get("rowgap", 34 if arrows else 16)
    style = spec.get("style", "tint")
    w = (CW - gap * (cols - 1)) / cols
    rows = [items[i:i + cols] for i in range(0, len(items), cols)]
    y = y0
    prev = None
    for r in rows:
        hs = [measure_card(w, c.get("title"), as_lines(c)) for c in r]
        h = max(hs)
        for i, c in enumerate(r):
            x = M + i * (w + gap)
            draw_card(S, x, y, w, h, c.get("title"), as_lines(c), c.get("accent", False), style, c.get("dashed", False))
            if arrows == "h" and i > 0:
                S.line(x - gap + 2, y + h / 2, x - 3, y + h / 2, True)
        if prev is not None and arrows:
            py, ph, pn = prev
            if cols == 1:
                cx = M + w / 2
                S.line(cx, py + ph + 2, cx, y - 3, True)
            else:
                lx = M + (pn - 1) * (w + gap) + w / 2
                mid = py + ph + rowgap / 2
                S.path(f"M{f(lx)} {f(py + ph + 2)}V{f(mid)}H{f(M + w / 2)}V{f(y - 3)}", True)
        prev = (y, h, len(r))
        y += h + rowgap
    return y - rowgap


# ---------- table ----------
def t_table(spec, S, y0):
    cols = spec["columns"]
    n = len(cols)
    fw = spec.get("first_w", 150 if cols[0] or True else 0)
    ow = (CW - fw) / (n - 1)
    ws = [fw] + [ow] * (n - 1)
    xs = [M]
    for wv in ws[:-1]:
        xs.append(xs[-1] + wv)
    y = y0
    hh = 34
    for i, c in enumerate(cols):
        if c:
            S.rect(xs[i] + 2, y, ws[i] - 4, hh, accent=(spec.get("accent_col") == i))
            S.text(xs[i] + 12, y + 21, c, 13, True, TP)
    y += hh + 6
    acc = spec.get("accent")  # [ligne, colonne]
    for ri, row in enumerate(spec["rows"]):
        cells = []
        for ci, cell in enumerate(row):
            lines = [cell] if isinstance(cell, str) else list(cell)
            ls = []
            for ln in lines:
                ls += wrap(ln, 13 if ci == 0 else 11.5, ws[ci] - 24, ci == 0)
            cells.append(ls)
        h = max(len(c) for c in cells) * 15 + 20
        for ci, ls in enumerate(cells):
            if acc == [ri, ci]:
                S.rect(xs[ci] + 2, y, ws[ci] - 4, h, accent=True)
            for k, ln in enumerate(ls):
                S.text(xs[ci] + 12, y + 20 + 15 * k, ln, 13 if ci == 0 else 11.5, ci == 0, TP if ci == 0 else TS)
        y += h
        S.line(M, y, M + CW, y, color=GRID, sw=1)
    return y


# ---------- timeline : lignes = périodes, colonnes = catégories ----------
def t_timeline(spec, S, y0):
    cols = spec["columns"]
    n = len(cols)
    lw = spec.get("label_w", 110)
    cwid = (CW - lw) / n
    y = y0
    for i, c in enumerate(cols):
        S.text(M + lw + i * cwid, y + 12, c, 13, True, TP)
    y += 22
    S.line(M, y, M + CW, y, color=AX, sw=1)
    y += 6
    for row in spec["rows"]:
        cells = []
        for i in range(n):
            ls = []
            for ln in (row["cells"][i] if i < len(row["cells"]) else []):
                acc = isinstance(ln, dict) and ln.get("accent")
                txt = ln["t"] if isinstance(ln, dict) else ln
                for l2 in wrap(txt, 11.5, cwid - 18, bool(acc)):
                    ls.append((l2, bool(acc)))
            cells.append(ls)
        h = max(len(c) for c in cells + [[0]]) * 16 + 18
        S.text(M, y + 20, row["label"], 13, True, TP)
        for i, ls in enumerate(cells):
            for k, (ln, acc) in enumerate(ls):
                S.text(M + lw + i * cwid, y + 20 + 16 * k, ln, 11.5, acc, ACC if acc else TS)
        y += h
        S.line(M, y, M + CW, y, color=GRID, sw=1)
        y += 6
    return y - 6


# ---------- tree : arbre de gauche à droite ----------
def t_tree(spec, S, y0):
    root = spec["root"]

    def depth(nd):
        return 1 + max([depth(c) for c in nd.get("children", [])] or [0])

    L = depth(root)
    gap = spec.get("gap", 34)
    defaults = {1: [CW], 2: [190], 3: [140, 190], 4: [120, 150, 170]}
    ws = list(spec.get("widths", defaults.get(L, [120] * (L - 1))))
    ws = (ws + [150] * (L - 1))[:L - 1]
    ws.append(CW - sum(ws) - gap * (L - 1))
    xs = [M]
    for wv in ws[:-1]:
        xs.append(xs[-1] + wv + gap)
    vg = spec.get("vgap", 12)

    def node_h(nd, lvl):
        sub = nd.get("sub")
        return measure_card(ws[lvl], nd["label"], ([sub] if sub else as_lines(nd) if ("lines" in nd or "text" in nd) else []))

    def shift(nd, dy):
        nd["_y"] += dy
        for c in nd.get("children", []):
            shift(c, dy)

    def layout(nd, lvl, top):
        nd["_h"] = node_h(nd, lvl)
        kids = nd.get("children", [])
        if not kids:
            nd["_y"] = top
            return top + nd["_h"]
        cur = top
        for c in kids:
            cur = layout(c, lvl + 1, cur) + vg
        cur -= vg
        first, last = kids[0], kids[-1]
        mid = (first["_y"] + first["_h"] / 2 + last["_y"] + last["_h"] / 2) / 2
        if nd["_h"] > cur - top:
            off = (nd["_h"] - (cur - top)) / 2
            for c in kids:
                shift(c, off)
            nd["_y"] = top
            return top + nd["_h"]
        nd["_y"] = mid - nd["_h"] / 2
        return cur

    bottom = layout(root, 0, y0)

    def draw(nd, lvl):
        x, w = xs[lvl], ws[lvl]
        sub = nd.get("sub")
        lines = [sub] if sub else (as_lines(nd) if ("lines" in nd or "text" in nd) else [])
        draw_card(S, x, nd["_y"], w, nd["_h"], nd["label"], lines, nd.get("accent", False), "tint" if lvl < L - 1 else spec.get("leaf_style", "tint"))
        for c in nd.get("children", []):
            x1, y1 = x + w, nd["_y"] + nd["_h"] / 2
            x2, y2 = xs[lvl + 1], c["_y"] + c["_h"] / 2
            xm = x1 + gap / 2
            S.path(f"M{f(x1)} {f(y1)}H{f(xm)}V{f(y2)}H{f(x2 - 2)}", False)
            draw(c, lvl + 1)

    draw(root, 0)
    return bottom


# ---------- ladder : questions en cascade, sorties à droite ----------
def t_ladder(spec, S, y0):
    lw = spec.get("left_w", 330)
    sw = spec.get("side_gap", 70)
    rw = CW - lw - sw
    between = spec.get("between_label", "")
    y = y0
    prev = None
    steps = spec["steps"]
    for i, st in enumerate(steps):
        lh = measure_card(lw, st["q"], [st["sub"]] if st.get("sub") else [])
        rh = measure_card(rw, st.get("out", ""), [st["out_sub"]] if st.get("out_sub") else [])
        h = max(lh, rh)
        if prev is not None:
            cx = M + lw / 2
            S.line(cx, prev + 2, cx, y - 3, True)
            if between:
                S.text(cx + 8, y - 6, between, 11.5)
        draw_card(S, M, y, lw, h, st["q"], [st["sub"]] if st.get("sub") else [], st.get("accent", False))
        if st.get("out"):
            draw_card(S, M + lw + sw, y, rw, h, st["out"], [st["out_sub"]] if st.get("out_sub") else [], st.get("out_accent", False), "plain")
            S.line(M + lw + 2, y + h / 2, M + lw + sw - 3, y + h / 2, True)
            if st.get("side_label"):
                S.text(M + lw + sw / 2, y + h / 2 - 6, st["side_label"], 11.5, anchor="middle")
        prev = y + h
        y += h + 32
    fin = spec.get("final")
    if fin:
        cx = M + CW / 2
        S.line(cx, prev + 2, cx, y - 3, True)
        if between and spec.get("final_label", True):
            S.text(cx + 8, y - 6, spec.get("final_label_text", "oui"), 11.5)
        h = measure_card(CW, fin.get("title"), as_lines(fin))
        draw_card(S, M, y, CW, h, fin.get("title"), as_lines(fin), True)
        y += h
    else:
        y -= 32
    return y


TYPES = dict(cards=t_cards, table=t_table, timeline=t_timeline, tree=t_tree, ladder=t_ladder)


def render(spec, sid):
    S = Svg(sid)
    title = spec["title"]
    tl = wrap(title, 15, CW, True)
    y = 34
    for i, ln in enumerate(tl):
        S.text(M, y + 20 * i, ln, 15, True, TP)
    y = y + 20 * (len(tl) - 1) + 26
    if spec.get("subtitle"):
        for ln in wrap(spec["subtitle"], 11.5, CW):
            S.text(M, y + 4, ln, 11.5, False, TS)
            y += 16
        y += 6
    end = TYPES[spec["type"]](spec, S, y)
    end += 22
    for ln in sum([wrap(s, 11.5, CW) for s in ([spec["note"]] if isinstance(spec.get("note"), str) else spec.get("note", []))], []):
        S.text(M, end, ln, 11.5, False, TS)
        end += 17
    H = int(math.ceil(end + 8))
    defs = (f'<defs><marker id="{sid}-arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0 0L10 5L0 10z" fill="{AX}"/></marker></defs>')
    head = f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{escape(title, {chr(34): "&quot;"})}" font-size="13" xmlns="http://www.w3.org/2000/svg">'
    body = "".join(S.b)
    first = body.index("</text>") + 7
    return head + body[:first] + defs + body[first:] + "</svg>"


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    sid = sys.argv[3] if len(sys.argv) > 3 else "demo"
    open(sys.argv[2], "w", encoding="utf-8").write(render(spec, sid))
