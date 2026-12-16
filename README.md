# LOADFLOW

Projet de troisième année en binôme, sujet 12. Préparer les expéditions, contrôler les chargements et repérer les départs qui exigent une intervention.

## Démarrer sur Mac ou Windows

Python 3.11 ou plus récent suffit pour générer les pages. Excel de bureau est nécessaire pour saisir via les deux UserForms. La démonstration utilise des fichiers locaux et fonctionne hors connexion.

| Système | Lanceur | Commande depuis la racine du projet |
|---|---|---|
| macOS | Double-clique sur **Lancer LOADFLOW.command** | `python3 -m loadflow config.json --watch --open` |
| Windows | Double-clique sur **Lancer LOADFLOW.cmd** | `py -3 -m loadflow config.json --watch --open` |

Le lanceur régénère les deux pages, ouvre le tableau de bord et laisse la surveillance active dans le terminal : chaque export ou sauvegarde met les pages à jour sur le disque, et la page se recharge automatiquement lorsque tu reviens dans le navigateur après être passé par Excel. Ferme la fenêtre du terminal ou fais Ctrl+C pour arrêter la surveillance. Pour les consulter sans Python, ouvre [le tableau de bord](web_output/dashboard_expeditions.html) dans ton navigateur et garde les deux HTML ensemble.

Pour mettre à jour les pages automatiquement pendant une séance, lance la surveillance :

```sh
python3 -m loadflow config.json --watch
python3 -m loadflow config.json --excel --watch
```

Le terminal surveille en permanence le CSV, le classeur, `config.json` et les modèles `ui/`, puis régénère les deux pages dès qu’un fichier change. En mode `--watch`, la page se recharge automatiquement quand tu reviens dans le navigateur après un passage dans Excel, sans réinitialiser la sélection pendant que tu utilises l’interface. `--reload 5` ajoute en plus un rechargement périodique toutes les 5 secondes, suspendu dès que tu interagis ; `--reload 0` désactive toute actualisation navigateur. La commande doit rester ouverte dans le terminal ; Ctrl+C l’arrête. Sous Windows, remplace `python3` par `py -3`.

## Ce que tu dois voir

Le jeu fictif décrit une journée d’exploitation d’un distributeur régional, DistriRhône, basé à Saint-Priest et livrant l’Auvergne-Rhône-Alpes et la Bourgogne-Franche-Comté : 82 palettes, 10 tournées et 3 palettes à quai non affectées. L’horloge d’exploitation est fixée à 14 h pour que la démo soit reproductible. La date de génération en bas de page est celle de ton ordinateur.

| Camion | Ce que tu peux vérifier | Résultat attendu |
|---|---|---|
| TR-101 Mâcon | Ouvre le camion et compare la 3D, l’isométrie et la vue de dessus | 5 palettes chargées, 2 250 kg sur 3 000, parti à 08:20 |
| TR-102 Saint-Étienne | Lis les contrôles prioritaires | 7 060 kg sur 8 000, palette `PL-080` manquante au départ |
| TR-104 Chambéry | Compare les deux jauges | 7 500 kg sur 8 000 (93,8 %) en vigilance |
| TR-105 Dijon | Sélectionne le camion, compare les jauges | 3 120 kg sur 3 000 (104 %) et 13,4 m³ sur 16, 4 chargées et 2 prévues |
| TR-106 Annecy | Lis les arrêts dans l’ordre de pose | 4, 3, 4, 3, 2, 2, 1, 1, 1 déclenche une erreur de séquence |
| TR-108 Grenoble | Compare les jauges poids et volume | 16,8 m³ sur 16 (105 %) en excès de volume |

**Tableau de bord** affiche les capacités et classe les interventions par gravité puis par heure. Un reste négatif indique un dépassement. **Flux d’expédition** regroupe les cartes par étape. Recherche `PL-035` pour retrouver une palette de Dijon. Réinitialise les filtres pour retrouver les 82 cartes. Les filtres agissent sur la vue, les indicateurs concernent le lot entier.

## Faire une vraie modification

Le circuit de soutenance commence dans Excel de bureau. Travaille sur une copie du dossier pour garder le jeu de référence intact.

1. Ouvre **data/LOADFLOW.xlsm**. Vérifie la provenance et le code des macros avant de les autoriser pour ce fichier. Ne modifie pas les réglages globaux de sécurité.
2. Dans **Palettes**, double-clique sur la ligne de PL-035 ou passe par **Développeur → Macros → OuvrirLOADFLOW → Exécuter**. Choisis PL-035 dans le formulaire.
3. Remplace 610 kg par **420 kg**. Enregistre la fiche. Le formulaire de contrôle permet de vérifier la valeur de 420 et d’exporter le CSV. Confirme son remplacement, autorise le fichier si Excel le demande sur Mac, puis ferme les formulaires et sauvegarde le classeur. La cellule D40 doit contenir 420.
4. Relance le lanceur. Si les pages sont déjà ouvertes, actualise-les avec ⌘R sur Mac ou Ctrl+R sur Windows. Regarde aussi le fichier source et l’heure indiqués en bas.
5. Dijon passe à 2 930 kg, soit **97,7 %**. La surcharge disparaît, la vigilance reste active car le seuil vaut 90 %. Pour reproduire la surcharge devant le professeur, remets 610, exporte et relance.

Le détail des formulaires est dans [le guide VBA](vba/README.md). Pour une nouvelle palette, utilise un ID unique comme PL-083. Saisis poids et volume positifs et numéro d’arrêt à partir de 1. Sans camion, laisse la pose vide et indique 0 pour le chargement. Avec un camion, attribue un rang de pose unique dans la tournée.

### Si les macros ne sont pas disponibles

Modifie D40 dans la feuille **Palettes**, sauvegarde le classeur au format .xlsm puis lance la lecture directe.

```sh
python3 -m loadflow config.json --excel --open
```

Sous Windows, remplace `python3` par `py -3`. La commande lit les cellules enregistrées sans lancer de macro et sans modifier le CSV. Elle permet de tester les calculs, mais la soutenance demande aussi la saisie VBA. Le lancement ordinaire revient au CSV. **Les deux modes remplacent les mêmes pages**, vérifie la source en pied de page.

## Comment ça marche

```mermaid
flowchart LR
  A[Formulaires VBA] <--> B[Excel]
  B -->|Export VBA| C[CSV]
  C --> D[Python]
  B -. Lecture directe optionnelle .-> D
  E[config.json] --> D
  D --> F[Tableau de bord]
  D --> G[Flux des expéditions]
  F <--> G
```

- **Excel** garde les saisies. Palettes est le registre, Tournees donne les références du formulaire, Parametres indique le fichier à exporter et le séparateur.
- **data/expeditions_camions.csv** est une photographie du registre. Sa première ligne doit rester `id;truck;kg;m3;rank;stop;loaded`. La pose indique quand charger, la livraison quand décharger. Le dernier champ vaut 1 si la palette est chargée, 0 sinon.
- **loadflow/domain.py** additionne les masses et les volumes de toutes les palettes affectées, même encore au quai. Il divise chaque total par la limite correspondante. Un dépassement de l’une des deux limites suffit. La séquence attendue par défaut est décroissante, par exemple 3, 2, 2, 1. Cette convention suppose une porte arrière et reste à confirmer avec l’enseignant.
- **loadflow/render.py** utilise les modèles de **ui/** pour fabriquer les deux pages autonomes de **web_output/**. Elles ne surveillent pas Excel en direct. Relance Python après chaque modification. Éditer un HTML à la main ne fonctionne que jusqu’à la génération suivante.

La charge moyenne est (75 + 88,2 + 65,7 + 93,8 + 104 + 67,5 + 91 + 74 + 81 + 77,7) / 10 = **81,8 %**. Chaque camion en alerte compte une fois, même si plusieurs limites sont dépassées. Les **17 palettes prêtes** sont affectées, non chargées et sans alerte de tournée. Les **2 départs imminents** sont ceux de TR-105 à 14 h 15 et TR-106 à 14 h 35, dans les 45 prochaines minutes.

## Changer une règle pour la soutenance

Dans **config.json**, repère `types`, puis `Fourgon`, puis `kg`. Remplace 3000 par 3500 et relance avec le CSV initial. Dijon passe à **89,1 %** et sort des alertes ; les autres fourgons bénéficient aussi de la limite. L’erreur de séquence d’Annecy et l’excès de volume de Grenoble restent visibles. Rétablis 3000 et relance.

| Clé | Rôle |
|---|---|
| types, trips | Limites en kg et m³, type, ville, heure et quai par camion |
| warning | Seuil de vigilance inclus, 0.9 pour 90 % |
| clock, window_min | Heure simulée HH:MM et horizon en minutes sur la même journée |
| expected_pallets | Manifeste facultatif, par code tournée. À l’heure de départ, chaque ID attendu qui manque à bord déclenche une alerte. |
| reverse_delivery | true pour les arrêts décroissants, false pour l’ordre croissant |
| priority_order, actions, labels | Gravité, recommandation et textes des pages |
| paths, separator | Chemins relatifs au JSON et séparateur commun au CSV et à Excel |

Utilise le point pour les décimales du JSON. Une modification de tournée doit aussi être reportée dans **Tournees**. Le dessin est indicatif et ne certifie ni la géométrie, ni la répartition sur les essieux, ni la sécurité du transport.

## Dépannage

| Message ou symptôme | Solution |
|---|---|
| No module named loadflow, Can't list, NO TESTS RAN, requirements-dev.lock introuvable | Place le terminal dans le dossier contenant `config.json` et `loadflow/`. |
| Le fichier HTML n’existe pas | Corrige l’erreur Python affichée, puis relance la génération. |
| La modification Excel n’apparaît pas | Vérifie que la commande `--watch` est toujours ouverte dans le terminal, sauvegarde et exporte, puis reviens dans le navigateur (la page se recharge au retour) ou fais ⌘R / Ctrl+R. |
| Ligne refusée | Vérifie l’ID, le code camion, les nombres positifs, le rang et la colonne Chargée. Les anciennes pages peuvent encore être présentes. |
| Le double-clic ne lance pas le formulaire | Essaie la macro OuvrirLOADFLOW dans Excel de bureau. La lecture directe reste disponible pour la démo des calculs. |
| Ruff introuvable | Installe l’outil de développement avec la commande ci-dessous. |

## Vérifications pour le binôme

Depuis **Project-VBA**, avec les données de démonstration initiales, exécute les commandes suivantes. Le test d’équivalence compare volontairement le classeur au CSV fourni.

```sh
python3 -m compileall -q loadflow tests
python3 -m unittest discover -v
python3 -m loadflow config.json
node --test tests/*.test.cjs
```

Node 22 sert aux essais JavaScript. Sous Windows, utilise `py -3` pour Python, `node --test tests/view.test.cjs` pour JavaScript et les exécutables de `.venv\Scripts` pour l’environnement virtuel. Pour installer uniquement l’outil de qualité dans un environnement isolé avec accès Internet, utilise les commandes suivantes.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.lock
.venv/bin/ruff check .
.venv/bin/ruff format --check .
```

Consulte [l’état réel de la V1](docs/15-ETAT-DU-PROJET.md), [le scénario oral](docs/12-SCENARIO-DE-DEMONSTRATION.md), [les règles](docs/03-REGLES-METIER.md), [le modèle UML](docs/05-MODELE-DE-DONNEES.md), [la matrice](docs/14-MATRICE-DE-CONFORMITE.md) et [la feuille de route](ROADMAP.md).
