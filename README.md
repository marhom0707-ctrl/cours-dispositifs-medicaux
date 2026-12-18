# Cours Dispositifs Médicaux

Site de cours sur les dispositifs médicaux (DM) : 64 cours, 184 schémas, un cours par famille de dispositifs, de la réglementation à la pharmacie hospitalière. Recherche plein texte, tableaux comparatifs, galerie de schémas, thème clair et sombre.

Le site est **statique** : une vraie page HTML par cours (`sutures.html`, `mdr.html`…), sans serveur ni base de données.

## Construire le site

```bash
pip install -r requirements.txt
python3 build_site.py            # écrit le site dans dist/
python3 check_site.py            # contrôle : liens, erreurs JS, mobile, recherche (nécessite playwright)
```

Ouvrir `dist/index.html` dans un navigateur suffit pour le consulter en local.

## Usage personnel (non publié)

Ce site est **privé** : il n'est pas publié sur Internet. Après `python3 build_site.py`, ouvrir `dist/index.html` (double-clic) suffit ; le dossier `dist/` peut aussi être copié sur une clé, un disque ou un autre ordinateur.
Volontairement, il n'y a pas de workflow GitHub Pages : une page Pages est publique même quand le dépôt est privé. Pour partager un jour le site avec quelques personnes seulement, il faudrait un hébergeur avec accès protégé (mot de passe ou liste d'adresses).

## Organisation du dépôt

| Chemin | Rôle |
|---|---|
| `kit/` | Le contenu des cours : `src/<id>.html` (texte), `svg/` (schémas), `courses.json` (fiches, parcours, renvois), `site.css`, scripts de fabrication. C'est le kit de l'artefact « Cours Dispositifs Médicaux », à l'identique. |
| `build_site.py` | Fabrique le site multi-pages : appelle `kit/build.py` puis découpe en une page par cours. |
| `assets/site.js` | Script du site (sommaire, recherche). |
| `check_site.py` | Contrôles automatiques du site construit. |

## Ajouter ou modifier un cours

1. Écrire `kit/src/<id>.html` et ses schémas `kit/svg/<id>_w<k>.json` (ou `.svg`).
2. Déclarer la fiche dans `kit/courses.json` (voir `kit/LISEZMOI.md` pour la trame et les champs).
3. `python3 build_site.py && python3 check_site.py`, puis commit et push.

> Les liens « document d'origine, modifiable » présents dans quatre cours pointent vers des documents privés : ils sont retirés du site construit.
