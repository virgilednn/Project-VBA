# LOADFLOW

Projet de troisième année en binôme, sujet 12. Préparer les expéditions, contrôler les chargements et repérer les départs qui exigent une intervention.

La chaîne complète va de la saisie dans **Excel/VBA** à l’export d’un **CSV**, puis au moteur **Python** (bibliothèque standard uniquement) qui produit deux pages HTML autonomes, consultables hors connexion : **Tableau de bord** et **Flux d’expédition**.

Le jeu fictif représente une journée d’exploitation d’un distributeur régional, **DistriRhône**, basé à Saint-Priest et livrant l’Auvergne-Rhône-Alpes et la Bourgogne-Franche-Comté : **82 palettes**, **10 tournées** et **3 palettes à quai non affectées**.

## Sommaire

- [Démarrer sur Mac ou Windows](#démarrer-sur-mac-ou-windows)
- [Arborescence du projet](#arborescence-du-projet)
- [Organigramme du code](#organigramme-du-code)
- [Rôles des modules](#rôles-des-modules)
- [Ce que tu dois voir](#ce-que-tu-dois-voir)
- [Modifier les données](#modifier-les-données)
- [Changer une règle pour la soutenance](#changer-une-règle-pour-la-soutenance)
- [Surveillance automatique](#surveillance-automatique)
- [Tests et vérifications](#tests-et-vérifications)
- [Dépannage](#dépannage)
- [Documentation](#documentation)

---

## Démarrer sur Mac ou Windows

Python 3.11 ou plus récent suffit pour générer les pages. Excel de bureau est nécessaire pour saisir via les deux UserForms. La démonstration utilise des fichiers locaux et fonctionne hors connexion.

| Système | Lanceur | Commande depuis la racine du projet |
|---|---|---|
| macOS | Double-clique sur **Lancer LOADFLOW.command** | `python3 -m loadflow config.json --watch --open` |
| Windows | Double-clique sur **Lancer LOADFLOW.cmd** | `py -3 -m loadflow config.json --watch --open` |

Le lanceur régénère les deux pages, ouvre le tableau de bord et laisse la surveillance active dans le terminal : chaque export ou sauvegarde met les pages à jour sur le disque, et la page se recharge automatiquement lorsque tu reviens dans le navigateur après être passé par Excel. Ferme la fenêtre du terminal ou fais Ctrl+C pour arrêter la surveillance.

Pour consulter les pages sans Python, ouvre [le tableau de bord](web_output/dashboard_expeditions.html) dans ton navigateur et garde les deux fichiers HTML ensemble : tout le CSS, le JavaScript, les SVG et les logos sont incorporés.

### Utilisation en ligne de commande

```sh
python3 -m loadflow config.json --open
python3 -m loadflow config.json --watch
python3 -m loadflow config.json --excel --open
python3 -m loadflow config.json --excel --watch
```

- `--excel` lit directement les cellules enregistrées du classeur `data/LOADFLOW.xlsm` au lieu du CSV.
- `--watch` surveille les sources, `config.json` et les modèles `ui/`, puis régénère les pages dès qu’un fichier change.
- `--open` ouvre le tableau de bord dans le navigateur par défaut.
- `--reload N` ajoute un rechargement périodique toutes les N secondes (suspendu dès qu’on clique dans la page).
- `--reload 0` désactive toute actualisation automatique du navigateur.

Sous Windows, remplace `python3` par `py -3`.

---

## Arborescence du projet

```text
Project-VBA/
├── config.json                     Configuration externe : flotte, seuils, horloge, libellés, chemins
├── data/
│   ├── LOADFLOW.xlsm               Classeur de livraison avec les deux UserForms et les macros
│   ├── LOADFLOW-test.xlsm          Ancienne copie d’essai (ne pas utiliser pour la soutenance)
│   └── expeditions_camions.csv     Export du registre, lu par Python
├── loadflow/                       Moteur Python (stdlib uniquement)
│   ├── __init__.py
│   ├── __main__.py                 CLI, génération, surveillance, publication atomique
│   ├── domain.py                   Palette, Trip, règles métier, contrôles et KPI
│   ├── validation.py               Validation complète de config.json
│   ├── excel.py                    Lecture du XLSM sans exécuter les macros
│   └── render.py                   Composition des deux pages HTML
├── ui/                             Modèles et ressources incorporées dans les pages
│   ├── layout.html                 Squelette commun (navigation, barre latérale, pied de page)
│   ├── style.css                   Mise en page, thèmes clair/sombre, composants
│   ├── scene3d.css / scene3d.js    Camion 3D CSS, rotation, zoom, recentrage
│   ├── truck.svg                   Vue isométrique SVG thémée
│   ├── charts.css / charts.js      Graphiques par défaut et constructeur de graphiques
│   ├── view.js                     Sélection camion, inspection, filtres et état dans l’URL
│   ├── theme.js                    Bascule thème clair/sombre
│   ├── logo.svg                    Logo LOADFLOW
│   └── logo-enim.png               Logo de l’école (intégré en data URI)
├── vba/                            Sources de maintenance du classeur
│   ├── frmAffectation.frm          UserForm de saisie et modification des palettes
│   ├── frmControle.frm             UserForm de contrôle, filtrage et export CSV
│   ├── modExpedition.bas           Validation, écriture Excel et export
│   ├── modInterface.bas            Chargement des listes et aide à la saisie
│   ├── FeuilPalettes.cls           Événements de la feuille Palettes
│   └── README.md                   Guide VBA
├── tests/
│   ├── test_project.py             Scénario témoin, limites, génération, ordre des contrôles
│   ├── test_domain_v1.py           Cas limites du contrat, des départs et de la publication
│   ├── test_excel.py               Équivalence CSV/XLSM et robustesse des cellules
│   ├── test_web_ui.py              KPI, vues 3D, registre, thèmes et labels
│   ├── test_watch.py               Veille, rechargement et chemins surveillés
│   └── view.test.cjs               Interactions JS et contrôles des pages générées
├── docs/                           Cadrage, règles, UML, scénario oral, matrice, état du projet
├── web_output/                     Livrables générés (ne pas éditer à la main)
│   ├── dashboard_expeditions.html
│   └── flux_expeditions.html
├── Lancer LOADFLOW.command         Lanceur macOS
├── Lancer LOADFLOW.cmd             Lanceur Windows
├── README.md
├── CHANGELOG.md
└── ROADMAP.md
```

---

## Organigramme du code

### Vue d’ensemble des fichiers et des flux

```mermaid
flowchart TB
  subgraph SRC["Sources et références"]
    XLSM["data/LOADFLOW.xlsm<br/>Palettes · Tournees · Parametres"]
    VBA["vba/<br/>frmAffectation · frmControle<br/>modExpedition · modInterface · FeuilPalettes"]
    CSV["data/expeditions_camions.csv"]
    CFG["config.json<br/>types · trips · warning · clock<br/>expected_pallets · labels · paths"]
  end

  subgraph PY["loadflow/ — moteur Python"]
    MAIN["__main__.py<br/>main · launch · generate · watch"]
    VAL["validation.py<br/>validate_config"]
    DOM["domain.py<br/>Palette · Trip · contrôles · KPI"]
    EXCEL["excel.py<br/>read_excel · value · excel_number"]
    REN["render.py<br/>Renderer · dashboard · flow"]
  end

  subgraph UI["ui/ — modèles et comportements locaux"]
    LAYOUT["layout.html · style.css"]
    SCENE["scene3d.css · scene3d.js · truck.svg"]
    CHARTS["charts.css · charts.js"]
    VIEW["view.js · theme.js"]
    ASSETS["logo.svg · logo-enim.png"]
  end

  subgraph TESTS["tests/"]
    PYTEST["test_project · test_domain_v1<br/>test_excel · test_web_ui · test_watch"]
    JSTEST["view.test.cjs"]
  end

  subgraph OUT["web_output/ — pages autonomes"]
    DASH["dashboard_expeditions.html"]
    FLOW["flux_expeditions.html"]
  end

  VBA <--> XLSM
  XLSM -->|"ExportLOADFLOW"| CSV
  XLSM -.->|"option --excel"| EXCEL
  CSV -->|"read_rows"| DOM
  EXCEL -->|"read_palettes"| DOM
  CFG --> MAIN
  CFG --> REN
  MAIN --> VAL
  MAIN --> DOM
  MAIN --> EXCEL
  MAIN --> REN
  VAL --> MAIN
  DOM --> REN
  REN --> LAYOUT
  REN --> SCENE
  REN --> CHARTS
  REN --> VIEW
  REN --> ASSETS
  REN --> DASH
  REN --> FLOW
  DASH <--> FLOW
  PYTEST --> MAIN
  PYTEST --> DOM
  PYTEST --> EXCEL
  PYTEST --> VAL
  PYTEST --> REN
  JSTEST --> VIEW
  JSTEST --> CHARTS
  JSTEST --> DASH
  JSTEST --> FLOW
```

### Chaîne d’exécution détaillée

```mermaid
flowchart TD
  CLI["python3 -m loadflow config.json<br/>--excel · --watch · --reload N · --open"]
  ARGS["arguments(argv)"]
  MAIN["main(argv)"]
  CFGREAD["read_config(path)"]
  LAUNCH["launch(args, cfg, label)"]
  RELOAD["reload_settings(args)"]
  GEN["generate(base, cfg, excel, reload, live)"]
  VC["validation.validate_config(cfg, source_key)"]

  VOPT["validate_options"]
  VFLEET["validate_fleet"]
  VPATH["validate_paths"]
  VMAN["validate_manifest"]
  VPRI["validate_priorities"]

  VDEST["validate_destinations"]
  SR["source_rows(base, cfg, excel)"]
  RR["domain.read_rows(path, cfg)"]
  VHEAD["validate_headers"]
  RPAL["read_palettes → parse_palette"]
  PAL["Palette (dataclass)"]
  RE["excel.read_excel(path, cfg)"]
  XCELLS["worksheet · strings · records<br/>value · excel_number"]
  BP["build_pages(base, cfg, rows, reload, live)"]
  TE["Trip.evaluate(code, rows, cfg) × 10"]
  MISS["missing_pallets"]
  CTRL["controls"]
  REN["Renderer(base, cfg, trips, rows)"]
  DASH["renderer.dashboard()"]
  FLOW["renderer.flow(rows)"]
  PAGE["renderer.page(...) → Template"]
  STAGE["stage_pages + replace_pages"]
  OUT["web_output/dashboard_expeditions.html<br/>web_output/flux_expeditions.html"]
  WATCH["watch(config_path, cfg, browser, label)"]
  SIG["watched_paths · watch_signature"]
  OPEN["open_dashboard(path)"]

  CLI --> ARGS --> MAIN --> CFGREAD --> LAUNCH
  LAUNCH --> RELOAD
  LAUNCH --> GEN
  LAUNCH -->|"--watch"| WATCH
  LAUNCH -->|"--open"| OPEN
  GEN --> VC
  VC --> VOPT
  VC --> VFLEET
  VC --> VPATH
  VC --> VMAN
  VC --> VPRI
  GEN --> VDEST
  GEN --> SR
  SR -->|"source CSV"| RR
  SR -->|"source XLSM"| RE
  RR --> VHEAD
  RR --> RPAL
  RPAL --> PAL
  RE --> XCELLS
  XCELLS --> RPAL
  GEN --> BP
  BP --> TE
  TE --> MISS
  TE --> CTRL
  BP --> REN
  REN --> DASH
  REN --> FLOW
  DASH --> PAGE
  FLOW --> PAGE
  BP --> STAGE
  STAGE --> OUT
  WATCH --> SIG
  WATCH -->|"fichier modifié"| GEN
  GEN --> OUT
```

### Logique par module

```mermaid
flowchart LR
  subgraph MAINM["__main__.py"]
    M1["main → arguments → read_config → launch"]
    M2["generate → validation → source_rows → build_pages → publication"]
    M3["watch → watch_signature → generate au changement"]
    M4["atomicité : stage_pages → replace_pages"]
  end

  subgraph DOMM["domain.py"]
    D1["read_rows → validate_headers → read_palettes → parse_palette"]
    D2["Trip.evaluate → limits_for · missing_pallets · controls"]
    D3["priority · action · remaining"]
    D4["summary · overview · stage_counts · truck_counts · stage · percent"]
  end

  subgraph VALM["validation.py"]
    V1["validate_config"]
    V2["options · fleet · paths · manifest · priorities · labels"]
  end

  subgraph EXM["excel.py"]
    E1["worksheet → strings → records"]
    E2["value → excel_number (bruit flottant)"]
    E3["read_excel → read_palettes"]
  end

  subgraph RENM["render.py"]
    R1["Renderer.dashboard → panels · 3D · iso · plan · table"]
    R2["Renderer.flow → cartes · colonnes · filtres"]
    R3["contrôles · registre · graphiques · builder"]
    R4["page → layout + assets + logo école + reload"]
  end

  M1 --> M2
  M2 --> V1
  M2 --> D1
  M2 --> D2
  M2 --> D3
  M2 --> D4
  M2 --> R1
  M2 --> R2
  M2 --> R3
  M2 --> R4
  V1 --> V2
  E3 --> D1
  D2 --> R1
  D4 --> R2
  M3 --> M2
  M2 --> M4
```

---

## Rôles des modules

| Fichier | Rôle | Éléments clés |
|---|---|---|
| `loadflow/__main__.py` | Point d’entrée et orchestration | `main`, `arguments`, `read_config`, `launch`, `generate`, `watch`, `validate_destinations`, `stage_pages`, `replace_pages`, `reload_settings`, `open_dashboard` |
| `loadflow/domain.py` | Modèle métier et calculs sans interface | `Palette`, `Trip`, `read_rows`, `parse_palette`, `Trip.evaluate`, `missing_pallets`, `limits_for`, `controls`, `priority`, `action`, `remaining`, `summary`, `overview`, `stage_counts`, `truck_counts`, `stage`, `percent` |
| `loadflow/validation.py` | Contrôle complet de `config.json` avant lecture/écriture | `validate_config`, `validate_options`, `validate_fleet`, `validate_paths`, `validate_manifest`, `validate_priorities`, `validate_ui_labels` |
| `loadflow/excel.py` | Relit le classeur enregistré sans exécuter ses macros | `read_excel`, `worksheet`, `strings`, `records`, `value`, `excel_number` |
| `loadflow/render.py` | Transforme les objets métier et les modèles en HTML autonome | `Renderer`, `dashboard`, `flow`, `page`, `panel`, `scene3d`, `scene`, `plan`, `charts`, `builder`, `control_table`, `registry_table`, `page_values`, `reload_meta`, `school_logo_uri` |
| `ui/layout.html` | Squelette commun aux deux pages | Navigation croisée, barre latérale, horloge simulée, emplacement du logo de l’école, pied de page |
| `ui/style.css` | Design system et responsive | Thème clair par défaut, thème sombre `[data-theme="dark"]`, composants, focus visible |
| `ui/scene3d.css` + `ui/scene3d.js` | Camion 3D interactif | Rotation au glisser/clavier, zoom, recentrage, sélection synchronisée des palettes |
| `ui/truck.svg` | Vue isométrique thémée | Camion, quai, palettes chargées/prévues/libres, sélection |
| `ui/charts.js` | Graphiques par défaut et constructeur | Agrégation, tri, barres, anneau, courbe, galerie en mémoire |
| `ui/view.js` | Interactions locales sans métier | Sélection camion, onglets de vue, inspection, recherche/filtres conservés dans l’URL (`#q=...`) |
| `ui/theme.js` | Bascule clair/sombre | Aucune persistance navigateur |
| `vba/modExpedition.bas` | Validation, écriture dans Excel et export CSV | `ErreurPalette`, `EcrirePalette`, `ExporterCSV` |
| `vba/modInterface.bas` | Chargement des références et parcours guidé | `ChargerTournees`, `LigneTournee` |
| `vba/frmAffectation.frm` | Saisie et modification d’une palette | Recherche, liste des tournées, contrôle des champs |
| `vba/frmControle.frm` | Contrôle, filtrage et export | Filtre par tournée, navigation aller-retour, export |

**Principes de séparation :**

- **Python calcule** les statuts, alertes, priorités, KPI et libellés métier.
- **Le HTML généré contient** les résultats déjà calculés ; il ne recalcule rien.
- **Le JavaScript** ne fait que sélectionner, filtrer, animer la scène 3D et les graphiques d’affichage.
- **`config.json`** porte les paramètres métier : aucune limite, heure ou libellé n’est codé en dur dans les pages.
- **Les pages sont autonomes** : CSS, JS, SVG et logos sont incorporés, sans requête réseau ni stockage navigateur.

---

## Ce que tu dois voir

L’horloge d’exploitation est fixée à **14:00** dans `config.json` pour que la démo soit reproductible. La date de génération en bas de page est celle de ton ordinateur.

| Camion | Ce que tu peux vérifier | Résultat attendu |
|---|---|---|
| TR-101 Mâcon | Ouvre le camion et compare la 3D, l’isométrie et la vue de dessus | 5 palettes chargées, 2 250 kg sur 3 000, parti à 08:20 |
| TR-102 Saint-Étienne | Lis les contrôles prioritaires | 7 060 kg sur 8 000, palette `PL-080` manquante au départ |
| TR-104 Chambéry | Compare les deux jauges | 7 500 kg sur 8 000 (93,8 %) en vigilance |
| TR-105 Dijon | Sélectionne le camion, compare les jauges | 3 120 kg sur 3 000 (104 %) et 13,4 m³ sur 16, 4 chargées et 2 prévues |
| TR-106 Annecy | Lis les arrêts dans l’ordre de pose | 4, 3, 4, 3, 2, 2, 1, 1, 1 déclenche une erreur de séquence |
| TR-108 Grenoble | Compare les jauges poids et volume | 16,8 m³ sur 16 (105 %) en excès de volume |

**Tableau de bord** : indicateurs clés (charge moyenne, camions en alerte, palettes prêtes, départs imminents), synthèse de flotte, plan de chargement par camion avec vues **3D**, **Isométrie**, **Vue de dessus** et **Tableau**, graphiques par défaut, constructeur de graphiques personnalisés, tableau des contrôles prioritaires et registre des 82 palettes.

**Flux d’expédition** : cartes regroupées en quatre étapes (**En attente**, **Affectées**, **En chargement**, **À contrôler**), recherche instantanée et filtres camion/étape. La recherche et les filtres sont conservés dans le fragment d’URL après un rechargement automatique. Recherche `PL-035` pour retrouver une palette de Dijon. Réinitialise les filtres pour retrouver les 82 cartes. Les filtres agissent sur la vue, les indicateurs concernent le lot entier.

**Thèmes** : clair par défaut, thème sombre via le bouton en haut à droite. Les deux thèmes s’appliquent aussi à la scène 3D et à la vue isométrique.

---

## Modifier les données

Le circuit de soutenance commence dans Excel de bureau. Travaille sur une copie du dossier pour garder le jeu de référence intact.

1. Ouvre **data/LOADFLOW.xlsm**. Vérifie la provenance et le code des macros avant de les autoriser pour ce fichier. Ne modifie pas les réglages globaux de sécurité.
2. Dans **Palettes**, double-clique sur la ligne de PL-035 ou passe par **Développeur → Macros → OuvrirLOADFLOW → Exécuter**. Choisis PL-035 dans le formulaire.
3. Remplace 610 kg par **420 kg**. Enregistre la fiche. Le formulaire de contrôle permet de vérifier la valeur de 420 et d’exporter le CSV. Confirme son remplacement, autorise le fichier si Excel le demande sur Mac, puis ferme les formulaires et sauvegarde le classeur. La cellule D40 doit contenir 420.
4. Laisse la surveillance active : les pages se régénèrent dès que le CSV change et se rechargent quand tu reviens dans le navigateur. Si tu as lancé une commande unique sans `--watch`, relance-la puis actualise avec ⌘R sur Mac ou Ctrl+R sur Windows. Regarde aussi le fichier source et l’heure indiqués en bas.
5. Dijon passe à 2 930 kg, soit **97,7 %**. La surcharge disparaît, la vigilance reste active car le seuil vaut 90 %. Pour reproduire la surcharge devant le professeur, remets 610, exporte et régénère.

Le détail des formulaires est dans [le guide VBA](vba/README.md). Pour une nouvelle palette, utilise un ID unique comme PL-083. Saisis poids et volume positifs et numéro d’arrêt à partir de 1. Sans camion, laisse la pose vide et indique 0 pour le chargement. Avec un camion, attribue un rang de pose unique dans la tournée.

### Si les macros ne sont pas disponibles

Modifie D40 dans la feuille **Palettes**, sauvegarde le classeur au format `.xlsm` puis lance la lecture directe :

```sh
python3 -m loadflow config.json --excel --open
```

Sous Windows, remplace `python3` par `py -3`. La commande lit les cellules enregistrées sans lancer de macro et sans modifier le CSV. Elle permet de tester les calculs, mais la soutenance demande aussi la saisie VBA. Le lancement ordinaire revient au CSV. **Les deux modes remplacent les mêmes pages** : vérifie la source en pied de page.

### Format des données

**`data/expeditions_camions.csv`** est une photographie du registre. Sa première ligne doit rester `id;truck;kg;m3;rank;stop;loaded` :

| Colonne | Signification |
|---|---|
| `id` | Identifiant unique de palette (`PL-001` à `PL-082`) |
| `truck` | Code de tournée (`TR-101` à `TR-110`) ou vide si la palette est à quai |
| `kg` | Masse en kilogrammes, nombre strictement positif |
| `m3` | Volume en mètres cubes, nombre strictement positif |
| `rank` | Rang de pose dans le camion (`1..n` sans trou), vide si non affectée |
| `stop` | Numéro d’arrêt de livraison, entier ≥ 1 |
| `loaded` | `1` si la palette est chargée, `0` sinon |

**`config.json`** centralise tous les paramètres externes :

| Clé | Rôle |
|---|---|
| `types`, `trips` | Limites en kg et m³ par type de véhicule ; type, ville, heure et quai par camion |
| `warning` | Seuil de vigilance inclus (`0.9` pour 90 %) |
| `clock`, `window_min` | Heure simulée `HH:MM` et horizon des départs imminents en minutes, sur la même journée |
| `expected_pallets` | Manifeste facultatif par tournée : à l’heure de départ, chaque ID attendu absent à bord déclenche une alerte |
| `reverse_delivery` | `true` pour des arrêts décroissants, `false` pour l’ordre croissant |
| `priority_order`, `actions` | Ordre de gravité des contrôles et action recommandée |
| `labels` | Tous les textes affichés dans les pages |
| `paths`, `separator` | Chemins relatifs au JSON et séparateur commun au CSV et à Excel |

Utilise le point pour les décimales du JSON. Une modification de tournée doit aussi être reportée dans la feuille **Tournees** du classeur. Le dessin est indicatif et ne certifie ni la géométrie, ni la répartition sur les essieux, ni la sécurité du transport.

---

## Changer une règle pour la soutenance

Dans **config.json**, repère `types`, puis `Fourgon`, puis `kg`. Remplace `3000` par `3500` et relance avec le CSV initial. Dijon passe à **89,1 %** et sort des alertes ; les autres fourgons bénéficient aussi de la limite. L’erreur de séquence d’Annecy et l’excès de volume de Grenoble restent visibles. Rétablis `3000` et relance.

### Calculs de référence

- Pour chaque tournée, Python additionne les masses et les volumes de toutes les palettes affectées, même encore au quai, puis divise chaque total par la limite correspondante.
- Un dépassement de l’une des deux limites déclenche `heavy` ou `large` ; les deux peuvent coexister. Entre `warning` inclus et 100 % inclus, le maximum des deux taux déclenche `near`.
- Les rangs de pose doivent être `1..n` sans trou ni doublon. Avec `reverse_delivery` actif, les arrêts doivent décroître ou rester égaux.
- Une alerte de tournée prime sur l’état individuel d’une palette. Le manifeste `expected_pallets` crée l’alerte `absent` à partir de l’heure de départ.
- La charge moyenne est la moyenne arithmétique non pondérée des taux massiques des 10 tournées : **81,8 %** sur le jeu témoin.
- Les **17 palettes prêtes** sont affectées, non chargées et sur une tournée sans alerte.
- Les **2 départs imminents** sont TR-105 à 14:15 et TR-106 à 14:35, dans les 45 prochaines minutes.

Le détail complet des règles est dans [docs/03-REGLES-METIER.md](docs/03-REGLES-METIER.md).

---

## Surveillance automatique

```sh
python3 -m loadflow config.json --watch
python3 -m loadflow config.json --excel --watch
```

Le terminal surveille en permanence le CSV, le classeur, `config.json` et les modèles `ui/`, puis régénère les deux pages dès qu’un fichier change (compter moins d’une seconde : polling 0,5 s + anti-rebond 0,3 s). En mode `--watch` :

- la page se recharge automatiquement quand tu reviens dans le navigateur après un passage dans Excel ;
- la sélection, les filtres et le thème ne sont pas réinitialisés tant que tu restes dans la page ;
- la recherche et les filtres du flux sont conservés dans l’URL (`#q=...`) après rechargement ;
- `--reload 5` ajoute un rechargement périodique toutes les 5 secondes, suspendu dès la première interaction ;
- `--reload 0` désactive toute actualisation navigateur ;
- Ctrl+C arrête la surveillance.

La commande doit rester ouverte dans le terminal : l’export VBA seul ne lance pas Python. Les lanceurs macOS et Windows démarrent directement `--watch --open`.

---

## Tests et vérifications

Depuis **Project-VBA**, avec les données de démonstration initiales, exécute les commandes suivantes. Le test d’équivalence compare volontairement le classeur au CSV fourni.

```sh
python3 -m compileall -q loadflow tests
python3 -m unittest discover -v
python3 -m loadflow config.json
node --test tests/*.test.cjs
```

La suite couvre **50 tests Python** et **11 tests Node** :

| Suite | Ce qui est vérifié |
|---|---|
| `tests/test_project.py` | Valeurs témoins, limites, seuils, ordre des contrôles, pages générées, plus de 12 palettes |
| `tests/test_domain_v1.py` | En-tête et lignes invalides, séquences, départs, manifeste, échec de génération, CLI |
| `tests/test_excel.py` | Équivalence CSV/XLSM, cellules Excel, bruit flottant, erreurs |
| `tests/test_web_ui.py` | KPI, 3D/iso, registre, graphiques, thèmes, labels, chemins |
| `tests/test_watch.py` | Surveillance, rechargement navigateur, options `--reload`, chemins surveillés |
| `tests/view.test.cjs` | Interactions JS, recherche persistante, thèmes, pages autonomes hors connexion |

Node 22 sert aux essais JavaScript. Sous Windows, utilise `py -3` pour Python, `node --test tests/view.test.cjs` pour JavaScript et les exécutables de `.venv\Scripts` pour l’environnement virtuel. Pour installer uniquement l’outil de qualité dans un environnement isolé avec accès Internet :

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.lock
.venv/bin/ruff check .
.venv/bin/ruff format --check .
```

---

## Dépannage

| Message ou symptôme | Solution |
|---|---|
| No module named loadflow, Can't list, NO TESTS RAN, requirements-dev.lock introuvable | Place le terminal dans le dossier contenant `config.json` et `loadflow/`. |
| Le fichier HTML n’existe pas | Corrige l’erreur Python affichée, puis relance la génération. |
| La modification Excel n’apparaît pas | Vérifie que la commande `--watch` est toujours ouverte dans le terminal, sauvegarde et exporte, puis reviens dans le navigateur (la page se recharge au retour) ou fais ⌘R / Ctrl+R. |
| La page se recharge sans arrêt | Tu utilises peut-être `--reload N` : le rechargement périodique s’arrête au premier clic ; sinon retire l’option ou utilise `--reload 0`. |
| Ligne refusée | Vérifie l’ID, le code camion, les nombres positifs, le rang et la colonne Chargée. Les anciennes pages peuvent encore être présentes. |
| Le double-clic ne lance pas le formulaire | Essaie la macro OuvrirLOADFLOW dans Excel de bureau. La lecture directe reste disponible pour la démo des calculs. |
| Ruff introuvable | Installe l’outil de développement avec les commandes de la section [Tests et vérifications](#tests-et-vérifications). |

---

## Documentation

- [État réel du projet](docs/15-ETAT-DU-PROJET.md)
- [Scénario de démonstration](docs/12-SCENARIO-DE-DEMONSTRATION.md)
- [Règles métier et calculs](docs/03-REGLES-METIER.md)
- [Modèle de données et UML](docs/05-MODELE-DE-DONNEES.md)
- [Architecture locale](docs/04-ARCHITECTURE.md)
- [Matrice de conformité](docs/14-MATRICE-DE-CONFORMITE.md)
- [Plan de tests](docs/10-PLAN-DE-TESTS.md)
- [Guide VBA](vba/README.md)
- [Feuille de route](ROADMAP.md)
