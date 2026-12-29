# Kit de construction du site « Cours Dispositifs Médicaux »

Le site est une seule page `index.html`, fabriquée par `build.py` à partir de ce dossier `kit/`.
Tout ce qu'il faut pour le reconstruire est ici ; rien d'autre n'est nécessaire.

## Contenu
- `courses.json` : la configuration. `parts` (3 grandes parties : cadre et organisation, socle transversal, spécialités), `groups` (domaines = spécialités médicales, dans l'ordre d'affichage, chacun avec sa `part`, son `icon`, sa couleur `color`/`color_dark`, avec leur couleur pastel `pastel`, encre `ink` et teinte sombre `dark`), `tracks` (parcours = « catégories » du site, chacune rattachée à un domaine par `group` ; champs `name`, `sub`, `why`, et `icon` : nom d'une icône de `CAT_ICONS` dans `build_site.py`, par défaut une icône générique), `courses` (fiche de chaque cours : id, titres, résumé, statut, fabricant, repère, date, `doc` éventuel, `figs`, `related`), `xref` (termes qui renvoient automatiquement vers un autre cours).
- `src/<id>.html` : le texte d'un cours. Un `<h1>`, puis une suite de `<h2>` (une section chacun) avec paragraphes, listes, tableaux `<table>` et liens `<a href>`. Un schéma se place par `<figure data-embed="node/<fig>"><figcaption>légende</figcaption></figure>`.
- `svg/<id>_w<k>.json` (par défaut, voir `SCHEMAGEN.md`) ou `svg/<id>_w<k>.svg` (à la main, pour les schémas anatomiques ou illustratifs) : le k-ième schéma du cours, dans l'ordre de `figs`. Pour un `.svg` à la main : SVG statique, `viewBox="0 0 760 H"`, avec `role="img"` et `aria-label` (le titre du schéma, repris dans la galerie). Couleurs uniquement par variables : `var(--cds-text-primary)`, `var(--cds-text-secondary)`, `var(--cds-chart-axis)`, `var(--cds-chart-grid)`, `var(--cds-chart-reference-tint)`, `var(--cds-chart-categorical-1)` (accent). Si le schéma a des `id` (marqueurs de flèche), les préfixer par `<id>_w<k>-`. Les planches d’anatomie chargent en plus une image `assets/anatomie/<id>_w<k>.webp` (chemin relatif au site : à publier avec la page unique si on utilise le kit seul).
- `site.css`, `site.js`, `build.py.txt`, `schemagen.py.txt`, `check.py.txt` (scripts Python : retirer le `.txt` avant de les lancer). `SCHEMAGEN.md` décrit le format des schémas JSON.
- `kit-bundle.json` (à la racine de l'artefact, hors du dossier `kit/`) : tout le kit en un seul fichier JSON `{chemin: contenu}`. Au début d'une session, le récupérer d'un seul appel puis le dépaqueter : `python3 -c "import json,os;[(os.makedirs(os.path.dirname('kit/'+k) or '.',exist_ok=True),open('kit/'+k,'w',encoding='utf-8').write(v)) for k,v in json.load(open('kit-bundle.json',encoding='utf-8')).items()]"` puis renommer `*.py.txt` en `*.py`. Le régénérer à chaque publication (`python3 bundle.py`).

## Ajouter un cours
1. Écrire `src/<id>.html` et ses schémas (`svg/<id>_w<k>.json`, ou `.svg` à la main).
2. Ajouter la fiche du cours dans `courses.json` (et une catégorie dans `tracks`, avec son `group` et son `icon`, si la spécialité est nouvelle ; viser 2 à 5 cours par catégorie, plutôt que d'agrandir une catégorie existante). L'ordre des cours dans un parcours est celui du fichier.
3. Garder les titres de section de la trame (L'essentiel en bref, Rappels…, Indications…, … pas à pas, Ce que dit la littérature, … DM et DMI du circuit, Réglementation…, Complications…, Tableau comparatif…, Points à retenir…, Sources…) : la grille « même rubrique dans chaque cours » s'appuie dessus.
4. `related` : 2 à 4 liens vers d'autres cours, chacun `{to, section, text}` où `section` est un motif cherché dans le titre de section (sans accents, minuscules) ou `null` pour le haut du cours. Ajouter aussi le lien retour dans les cours concernés.
5. Construire : `python3 build.py <dossier kit> <index.html>` (Python 3 et `beautifulsoup4`).
6. Contrôler : `python3 check.py <index.html>` (liens cassés, erreurs JS, débordement mobile, textes de schémas qui sortent de leur boîte). Ne regarder une image que si un problème est signalé.
7. Publier en un seul passage `index.html` et les fichiers du kit modifiés ou ajoutés (mode patch).

## Cours de cadre (réglementation, vigilance, accès au marché)
Les cours qui ne portent pas sur un dispositif (droit, règlement européen, qualité, risques, dossier technique, évaluation clinique, IUD, export, HAS, financement, ANSM, matériovigilance, DM innovant) utilisent trois champs de plus dans `courses.json` :
- `grille: false` : le cours n'entre pas dans le tableau « La même rubrique dans chaque cours » (réservé aux cours consacrés à un DM). Les schémas, eux, figurent bien dans les planches.
- `labels` : intitulés de la fiche, par exemple `{"statut":"Nature","fabricant":"Intervenant","repere":"Texte de référence"}` (par défaut : Statut, Fabricant, Repère réglementaire).
- Les champs `fabricant` et `repere` contiennent alors l'intervenant du cours d'origine et le texte de référence principal.
Trame minimale de ces cours : « L'essentiel en bref » en premier, une section « Points à retenir et questions types » (6 à 10 questions-réponses, utilisables pour Anki) et « Sources et liens » en dernier ; les sections intermédiaires sont propres au sujet. Chaque cours indique « d'après le cours de … » pour ce qui vient des supports du DU DMI (Lille, novembre 2025) et date « état au … » ce qui a été vérifié sur le web.
Ordre d'affichage : les domaines de `groups` (réglementation et marché, hôpital et fondamentaux, cœur et vaisseaux, os et face, digestif et pelvis, sens et douleur), puis les parcours dans l'ordre de `tracks` à l'intérieur de chaque domaine. Garder la palette pastel : les couleurs se règlent par domaine, jamais par cours.

## Formats, budget de recherche, publication (règles de travail)
- **Format** (défaut : standard) : court (environ 2 000 mots, 6 à 8 sections : L'essentiel en bref, Indications, Le DM, Réglementation, Complications, Points à retenir, Sources ; 1 à 2 schémas), standard (environ 3 500 mots, trame complète, 2 à 3 schémas), long (cours centraux seulement, 6 000 mots au plus). Ne pas dépasser le format choisi.
- **Sous-agents** : un seul par groupe de cours proches ; aucun pour une retouche ou une mise à jour.
- **Recherche web** : mode standard par défaut, extended seulement pour le pointu ou le récent. Budget : 4 à 6 recherches (court), 8 à 12 (standard), davantage (long). Ne pas chercher ce que le support du cours donne déjà ; chercher d'abord ce qui bouge : réglementation, avis HAS, alertes ANSM, prix et financement.
- **Publication** : une seule fois par cours ou par lot, après toutes les corrections, avec `index.html`, les fichiers du kit modifiés et `kit-bundle.json` régénéré (`python3 bundle.py <kit> kit-bundle.json`).
