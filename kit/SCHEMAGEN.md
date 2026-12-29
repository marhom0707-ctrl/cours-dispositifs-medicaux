# Générateur de schémas (`schemagen.py`)

Par défaut, un schéma se décrit en JSON : `svg/<id>_w<k>.json`. `build.py` le transforme en SVG
(retour à la ligne et hauteur des boîtes calculés, couleurs par variables du site, marqueurs préfixés).
Un `.svg` écrit à la main reste possible (même nom, extension `.svg`) : à réserver aux schémas anatomiques ou
illustratifs que le générateur ne sait pas faire (coupes, silhouettes, pièces d'un implant). Si les deux existent, le `.json` l'emporte.

Champs communs : `type`, `title` (la conclusion du schéma, repris dans la galerie), `subtitle` (option), `note` (texte ou liste de textes sous le schéma : source, lecture, limites).
Les textes se mettent en toutes lettres : le générateur coupe les lignes. Largeur utile : 712 px.

## Types
- `cards` : grille de cartes. `cols` (défaut 3), `cards: [{title, text|lines, accent, dashed}]`.
  `arrows: "h"` = étapes en rangées reliées par des flèches ; `cols: 1` + `arrows: "v"` = étapes en colonne. Une carte `accent` = la conclusion du schéma (une seule).
- `table` : `columns: ["", "A", "B"]`, `rows: [["libellé", "cellule", "cellule"]]`, `first_w` (largeur de la 1re colonne), `accent: [ligne, colonne]` (une cellule), `accent_col`.
- `timeline` : `columns: ["International", "France"]`, `rows: [{label: "2015-2019", cells: [[lignes…], [lignes…]]}]` ; une ligne peut être `{"t": "…", "accent": true}`.
- `tree` : arbre de gauche à droite. `root: {label, sub|text, accent, children: [...]}`, `widths` (largeur des colonnes sauf la dernière ; garder la colonne des feuilles ≥ 220 px).
- `ladder` : questions en cascade avec sorties à droite. `steps: [{q, sub, out, out_sub, side_label, accent}]`, `between_label` (ex. « oui »), `left_w`, `final: {title, text}`, `final_label_text` (défaut « oui »).

## Règles
- Un seul élément en accent (la conclusion). Ne dessiner que ce que le cours ou les sources affirment.
- Tester : `python3 schemagen.py spec.json test.svg <id>_w<k>` ; puis `python3 build.py <kit> <index.html>` et `python3 check.py <index.html>`.
