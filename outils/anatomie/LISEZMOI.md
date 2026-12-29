# Planches d'anatomie

Fabrique les images `assets/anatomie/<id>.webp` et les schémas légendés `kit/svg/<id>.svg` (`<id>` = `<cours>_w<k>`).
À relancer seulement pour ajouter ou corriger une planche : la construction du site n'en a pas besoin.

## Préparer (une fois)

```
pip install numpy scipy pillow playwright
npm pack @authorod/svitylo-3d-anatomy-data@1.2.0   # puis décompresser l'archive : <données> = package/releases/1.2.0
npm install three                                  # <three> = node_modules/three
```

## Fabriquer

```
python3 planches.py <données> <three>                    # toutes les planches 3D
python3 planches.py <données> <three> menisque_w2        # une seule
python3 dessins.py                                       # les 5 dessins faits à la main
```

- Une planche se décrit par `P(...)` dans un fichier `planches_*.py` (voir `specs.py`) : structures à montrer et couleurs, légendes, cadrage, coupe éventuelle.
- Une liste de structures s'écrit en texte, en liste ou en listes imbriquées ; une expression régulière s'écrit entre barres (`/…$/`). L'option `gros` d'une partie (en mm) épaissit les nerfs, canaux et ganglions trop fins pour être lus.
- L'ancre de chaque légende est calculée sur les pixels visibles de la structure. « CACHÉ » signale une légende dont la structure ne se voit pas : la retirer ou changer l'angle.
- Repère du modèle : x vers la gauche du patient, y vers le haut, z vers l'avant.
- Les sinus maxillaires manquent dans le modèle. Les faisceaux du trapèze y sont nommés à l'envers : `ascending_part…` est la partie haute.
- Dans le cours : ajouter un nom à la fin de `figs` (`kit/courses.json`), puis `<figure data-embed="node/<nom>">` et une phrase de lecture dans `kit/src/<cours>.html`.

## Limites

Modèle d'un homme adulte. Le corps ciliaire et le rétinaculum des fléchisseurs ne sont pas utilisables dans ce modèle (absent ou mal placé) : le canal carpien, le bassin féminin, le sein, la peau et la suture de paroi sont dessinés à la main dans `dessins.py`, sans échelle.

## Licences

Les images dérivées sont diffusées sous [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.fr), avec le crédit écrit sous chaque planche.

| Source | Structures | Licence |
|---|---|---|
| [Z-Anatomy](https://www.z-anatomy.com/), d'après BodyParts3D (DBCLS) | presque tout | CC BY-SA 4.0 |
| Brain for Blender (Anderson M. Winkler) | cortex, substance blanche | CC BY-SA 3.0 |
| Human Reference Atlas (K. Browne, H. Schlehlein) | reins, uretères | CC BY 4.0 |
| OpenEar « Delta » (Sieber, Andersen, Sørensen, Mikkelsen) | oreille moyenne et interne | CC BY 4.0 |

Données réunies par le paquet npm `@authorod/svitylo-3d-anatomy-data` 1.2.0 (détails dans ses fichiers `LICENSES.md` et `ATTRIBUTION.md`).
