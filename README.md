# Cours de santé

Site de cours de médecine et de pharmacie, organisé en **matières** (dispositifs médicaux, médicaments, anatomie, pathologies, microbiologie, gestes et examens). 303 cours et 492 schémas : 92 cours en « Dispositifs médicaux », 31 en « Anatomie », 59 en « Pathologies », 36 en « Microbiologie », 20 en « Gestes et examens », 65 en « Médicaments ». Les rappels d'anatomie, de maladies et de médicaments des cours de DM ont leur propre cours ; le cours de DM garde ce qui sert au dispositif et commence par un renvoi « À revoir d'abord ». Les catégories sans cours montrent des renvois et la liste des cours à écrire.

**Où ranger un cours ?** Son sujet principal décide : un produit va en Dispositifs médicaux ou en Médicaments, une maladie en Pathologies, un microbe en Microbiologie, un geste ou un examen en Gestes et examens, une partie du corps en Anatomie. Un cours n'est rangé qu'à un endroit ; les autres matières y renvoient (`links`).

**Trames :** une par matière (`trame-<id>.html`, contenu dans `data/trames.json`), avec les sections à remplir et un bouton pour copier le modèle.

Organisation : matière → partie → domaine → catégorie → cours (`matiere-<id>.html`, `domaine-<id>.html`, `categorie-<id>.html`, `<cours>.html`). Navigation par domaine (menu, arbre latéral, fil d'Ariane, sommaire de page), recherche plein texte (touche `/`), tableaux comparatifs, galerie de schémas filtrable, thème clair et sombre.

Le site est **statique** : une vraie page HTML par cours (`sutures.html`, `mdr.html`…), par catégorie (`categorie-<id>.html`), par domaine (`domaine-<id>.html`) et par matière (`matiere-<id>.html`), sans serveur ni base de données.

## Construire le site

```bash
pip install -r requirements.txt
python3 build_site.py            # écrit le site dans dist/
pip install -r requirements-dev.txt && python3 -m playwright install chromium   # une fois
python3 check_site.py            # contrôle : liens, poids, glossaire, erreurs JS, mobile, recherche, fraîcheur
```

Ouvrir `dist/index.html` dans un navigateur suffit pour le consulter en local.

## Mettre en ligne (GitHub Pages)

Le workflow `.github/workflows/pages.yml` reconstruit et publie le site à chaque mise à jour de `main`.
Une seule fois, dans le dépôt : **Settings → Pages → Build and deployment → Source : GitHub Actions**.
L'adresse est `https://<compte>.github.io/cours-dispositifs-medicaux/`.
En local, `python3 build_site.py` puis `dist/index.html` suffisent.

## Contrôle automatique

`check_site.py` tourne à chaque pull request (`.github/workflows/check.yml`) et **avant chaque publication** (`pages.yml`) : un échec bloque le déploiement. Il vérifie :
liens et ancres internes, budgets de poids (page de cours ≤ 300 Ko, galerie ≤ 1,1 Mo, index de recherche par fichier), infobulles du glossaire, erreurs JavaScript, débordement horizontal sur téléphone,
recherche (synonymes, fautes de frappe, filtre par domaine), bandeau « à revérifier » (date simulée) et bascule du thème.

## Fraîcheur, glossaire, recherche

- **Fraîcheur :** la date « Mis à jour » de chaque cours est comparée à la date du jour *dans le navigateur* : au-delà de six mois, badge « À revérifier » sur le cours et ses cartes, bandeau en tête de cours, et section « À revérifier » sur l'accueil (un an : rouge). Aucune reconstruction n'est nécessaire pour qu'un cours « vieillisse ». Le build signale les cours concernés (et un avertissement dans GitHub Actions).
- **Glossaire :** `data/glossaire.json` (sigle, forme longue, définition, thème). Il alimente la page `glossaire.html`, les infobulles (1re occurrence de chaque sigle dans un cours, définitions chargées au premier survol) et les synonymes de la recherche (sigle ↔ forme longue). `"tip": false` désactive l'infobulle d'un sigle ambigu ; `"s"` ajoute des synonymes de recherche ; `"re"` précise comment compter où il est utilisé.
- **Recherche :** touche `/` ou Ctrl/Cmd+K. Un petit fichier (`search-core.js`, titres, glossaire, synonymes) se charge à l'ouverture, puis le texte intégral par domaine (`search-<domaine>.js`) seulement pour les domaines cherchés. Tolère les fautes de frappe (distance d'édition 1 ou 2) et se limite à un domaine d'un clic.

## Organisation du dépôt

| Chemin | Rôle |
|---|---|
| `kit/` | Le contenu des cours : `src/<id>.html` (texte), `svg/` (schémas), `courses.json` (fiches, parcours, renvois), `site.css`, scripts de fabrication. C'est le kit de l'artefact « Cours Dispositifs Médicaux », à l'identique. |
| `build_site.py` | Fabrique le site multi-pages : appelle `kit/build.py` puis découpe en une page par cours. |
| `assets/site.css`, `assets/site.js` | Charte graphique (thème clair/sombre, couleurs par domaine) et script (navigation, menu des domaines, recherche ⌘K, sommaire de page). |
| `assets/anatomie/`, `outils/anatomie/` | Images des planches d’anatomie (CC BY-SA 4.0) et scripts qui les fabriquent : voir `outils/anatomie/LISEZMOI.md`. |
| `assets/photos/`, `kit/photos.json` | Photos et radios de dispositifs, sous licence libre : titre, légende, auteur, source et licence de chacune (voir `kit/LISEZMOI.md`). |
| `assets/fonts/` | Polices IBM Plex Sans et Mono, hébergées localement (licence SIL OFL, voir `OFL.txt`) : aucune requête vers un service tiers. |
| `data/glossaire.json` | Glossaire (voir ci-dessus). |
| `data/trames.json` | Trame d'un cours pour chaque matière : fiche, sections, schémas, sources. |
| `check_site.py` | Contrôles automatiques du site construit. |

## Ajouter ou modifier un cours

1. Écrire `kit/src/<id>.html` et ses schémas `kit/svg/<id>_w<k>.json` (ou `.svg`).
2. Déclarer la fiche dans `kit/courses.json` (voir `kit/LISEZMOI.md` pour la trame et les champs).
3. `python3 build_site.py && python3 check_site.py`, puis commit et push sur `main` : le site se met à jour.

> Les liens « document d'origine, modifiable » présents dans quatre cours pointent vers des documents privés : ils sont retirés du site construit.

Site pédagogique personnel et non officiel : il ne remplace ni les textes en vigueur ni les notices des fabricants.
