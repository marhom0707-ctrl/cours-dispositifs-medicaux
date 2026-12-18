#!/usr/bin/env python3
"""Régénère kit-bundle.json (tout le kit en un fichier). Usage : python3 bundle.py <dossier kit> <sortie.json>"""
import json, os, sys
kit, out = sys.argv[1], sys.argv[2]
d = {}
for r, _, fs in os.walk(kit):
    if "/new" in r or "__pycache__" in r:
        continue
    for f in fs:
        if f in ("index.html",) or f.endswith((".pyc", ".bak")):
            continue
        p = os.path.join(r, f)
        d[os.path.relpath(p, kit)] = open(p, encoding="utf-8").read()
json.dump(d, open(out, "w", encoding="utf-8"), ensure_ascii=False)
