# LOADFLOW

**Smart Logistics. Perfect Loading.**

Sujet 12 • Préparation des expéditions et chargement des camions • Binôme de troisième année.

La phase 0 fournit un exemple reproductible de la partie CSV → Python → HTML. Les 17 palettes et les quatre tournées sont fictives. Excel/VBA reste à développer. Ce projet pédagogique ne valide aucune opération réelle de transport.

## Démarrage sur Mac

Depuis Project-VBA avec Python 3.11 ou supérieur, sans installation de bibliothèque ni serveur.

```sh
python3 -m loadflow config.json
open web_output/dashboard_expeditions.html
```

Sous Windows, utiliser `py -3 -m loadflow config.json` puis ouvrir le tableau de bord par double-clic. Garder les deux pages dans le même dossier. Sélectionner TR-208 pour examiner la surcharge, puis ouvrir le flux. Après toute modification du CSV ou du JSON, relancer et actualiser les deux onglets. En cas d'échec, les pages précédentes peuvent rester sur disque. Vérifier la date de génération.

## Développement

```sh
python3 -m compileall -q loadflow tests
python3 -m unittest discover -v
node --test tests/view.test.cjs
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.lock
.venv/bin/ruff check .
.venv/bin/ruff format --check .
```

Node 22 sert au test du sélecteur. Ruff est le seul outil Python externe de développement. Le premier téléchargement exige un accès au registre. Aucun secret ni fichier client dans les jeux suivis.

Lire [la mémoire](docs/15-ETAT-DU-PROJET.md), [le cadrage](docs/01-CAHIER-DES-CHARGES.md), [la matrice](docs/14-MATRICE-DE-CONFORMITE.md) et [la feuille de route](ROADMAP.md). Les documents 03 à 05 décrivent le moteur, 06 à 09 le produit, 10 à 13 la recette et les choix.
