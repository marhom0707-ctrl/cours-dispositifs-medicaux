# Cours Dispositifs Médicaux

Site de cours sur les dispositifs médicaux (DM) : 64 cours, 184 schémas, un cours par famille de dispositifs, de la réglementation à la pharmacie hospitalière. Navigation par domaine (menu, arbre latéral, fil d'Ariane, sommaire de page), recherche plein texte (touche `/`), tableaux comparatifs, galerie de schémas filtrable, thème clair et sombre.

Le site est **statique** : une vraie page HTML par cours (`sutures.html`, `mdr.html`…) et par domaine (`domaine-<id>.html`), sans serveur ni base de données.

## Construire le site

```bash
pip install -r requirements.txt
python3 build_site.py            # écrit le site dans dist/
python3 check_site.py            # contrôle : liens, erreurs JS, mobile, recherche (nécessite playwright)
```

Ouvrir `dist/index.html` dans un navigateur suffit pour le consulter en local.

## Mettre en ligne (GitHub Pages)

Le workflow `.github/workflows/pages.yml` reconstruit et publie le site à chaque mise à jour de `main`.
Une seule fois, dans le dépôt : **Settings → Pages → Build and deployment → Source : GitHub Actions**.
L'adresse est `https://<compte>.github.io/cours-dispositifs-medicaux/`.
En local, `python3 build_site.py` puis `dist/index.html` suffisent.

## Organisation du dépôt

| Chemin | Rôle |
|---|---|
| `kit/` | Le contenu des cours : `src/<id>.html` (texte), `svg/` (schémas), `courses.json` (fiches, parcours, renvois), `site.css`, scripts de fabrication. C'est le kit de l'artefact « Cours Dispositifs Médicaux », à l'identique. |
| `build_site.py` | Fabrique le site multi-pages : appelle `kit/build.py` puis découpe en une page par cours. |
| `assets/site.css`, `assets/site.js` | Charte graphique (thème clair/sombre, couleurs par domaine) et script (navigation, menu des domaines, recherche ⌘K, sommaire de page). |
| `assets/fonts/` | Polices IBM Plex Sans et Mono, hébergées localement (licence SIL OFL, voir `OFL.txt`) : aucune requête vers un service tiers. |
| `check_site.py` | Contrôles automatiques du site construit. |

## Ajouter ou modifier un cours

1. Écrire `kit/src/<id>.html` et ses schémas `kit/svg/<id>_w<k>.json` (ou `.svg`).
2. Déclarer la fiche dans `kit/courses.json` (voir `kit/LISEZMOI.md` pour la trame et les champs).
3. `python3 build_site.py && python3 check_site.py`, puis commit et push sur `main` : le site se met à jour.

> Les liens « document d'origine, modifiable » présents dans quatre cours pointent vers des documents privés : ils sont retirés du site construit.

Site pédagogique personnel et non officiel : il ne remplace ni les textes en vigueur ni les notices des fabricants.
