# Recette LOADFLOW

Rejouer les tests ci-dessous sur deux copies indépendantes du projet, une sous macOS et une sous Windows, depuis un dossier local dont le chemin contient un espace et un accent. Utiliser Excel de bureau et le classeur de livraison `data/LOADFLOW.xlsm`. Repartir du jeu initial avant chaque scénario qui modifie les entrées. Les références T1 à T9 correspondent à la [matrice de conformité](14-MATRICE-DE-CONFORMITE.md).

## Vérifications automatiques

Depuis la racine du projet, exécuter les mêmes vérifications avec le lanceur Python du poste. La lecture directe du classeur utilisée par les tests s’appuie sur les cellules enregistrées. La recette T2 ci-dessous exécute les macros dans Excel.

| Contrôle | macOS | Windows (PowerShell) |
|---|---|---|
| Compilation Python | `python3 -m compileall -q loadflow tests` | `py -3 -m compileall -q loadflow tests` |
| Domaine et génération | `python3 -m unittest discover -v` | `py -3 -m unittest discover -v` |
| Interactions JavaScript | `node --test tests/view.test.cjs` | `node --test tests/view.test.cjs` |
| Génération du lot de recette | `python3 -m loadflow config.json` | `py -3 -m loadflow config.json` |

Exécuter aussi les commandes Ruff du [README](../README.md) dans l’environnement de développement. Reporter pour chaque poste la version du système, d’Excel, de Python, de Node et du navigateur, la révision testée, la date et le résultat. Utiliser **Réussi**, **Échec** ou **Non exécuté**. Joindre la commande, la sortie ou la capture pertinente à chaque résultat.

## Vérifications par exigence

| Test | Protocole et résultat attendu | Preuve à conserver |
|---|---|---|
| T1 — Cadrage | Relire le sujet et faire valider les outils, le sens de pose, la définition des indicateurs, l’horizon des départs et le périmètre des palettes attendues. | Compte rendu TP1 et décisions du client. |
| T2 — Saisie et export | Ouvrir le formulaire d’affectation depuis le classeur. Naviguer vers le formulaire de contrôle, filtrer Dijon, sélectionner `PL-035` puis revenir sur cette fiche. Vérifier la réaction des listes et champs. Essayer un poids nul et confirmer que la ligne garde ses valeurs. Saisir `PL-083` en attente, avec poids `750,5`, volume `3,25`, arrêt 1, rang vide et chargée désactivé. Enregistrer, fermer et rouvrir le classeur. Retrouver la fiche par l’identifiant et corriger le poids à 751. Vérifier qu’une seule ligne `PL-083` existe. Exporter depuis le contrôle, comparer la ligne `PL-083;;751;3.25;;1;0` et générer les pages. Le flux présente 83 palettes, dont 4 en attente. | Captures des deux UserForms, de la ligne persistée et des pages. Copie du CSV exporté sous chaque système. |
| T3 — Projet VBA | Dans l’éditeur VBA, lancer **Débogage → Compiler VBAProject**. Vérifier les références disponibles, `Option Explicit`, les variables typées, les commentaires et les événements. Compter dans un même module standard au moins trois `Function` et trois `Sub` avec paramètres typés. | Version d’Excel, résultat de compilation et liste des six signatures. |
| T4 — Calculs | Vérifier les témoins ci-dessous. Rejouer les limites avec égalité exacte, seuil inclus, dépassement simultané des deux capacités, séquences inversées, rang manquant et rang répété. Pour les départs, vérifier 14 h 00 et 14 h 45 inclus, 13 h 59 et 14 h 46 exclus avec une horloge à 14 h 00 et une fenêtre de 45 min. À 23 h 59, un départ à 00 h 00 est hors fenêtre selon la convention de journée unique. Vérifier le manifeste livré : `PL-080` est attendue sur TR-102 et reste non chargée, si bien que Saint-Étienne affiche l’alerte de palettes manquantes au départ. Rejouer le cas sur TR-109 à 16 h 20 avec `expected_pallets`. | Sortie des tests Python et comparaison des résultats à la main. |
| T5 — Entrées invalides et style | Rejouer l’en-tête seul, une colonne obligatoire absente, un identifiant répété, un camion inconnu, une mesure nulle ou non finie, un chargement sans camion, une heure invalide et un JSON mal formé. Le message situe les erreurs de saisie ou configuration et la dernière paire HTML exploitable reste disponible après un échec ordinaire de génération. Vérifier PEP 8, les docstrings et la limite de 25 lignes par fonction. | Sorties des tests et code de retour du générateur sur une entrée refusée. |
| T6 — Paire HTML | Générer les deux fichiers en une commande et vérifier qu’ils indiquent la même source et le même horodatage. Relire le JavaScript et vérifier que Python fournit les badges, causes, priorités et indicateurs. Exécuter les tests d’interactions sous Node. | Deux sorties du même lot et résultat des tests d’interactions. |
| T7 — Navigateur hors connexion | Copier seulement les deux HTML dans un autre dossier et couper la connexion. Tester les liens dans les deux sens à 1440 × 900, 1024 × 768, 768 × 1024 et 390 × 844. Vérifier l’absence d’erreur dans la console, la lisibilité à 200 %, le focus visible et l’utilisation au clavier des filtres, panneaux et inspecteurs. Rechercher `PL-035`, cumuler les filtres, essayer une recherche sans résultat, puis réinitialiser. Vérifier l’alignement entre plan, détail de palette et contrôle sélectionné. | Relevé par navigateur et taille, captures des pages et de la console. |
| T8 — Circuit complet | Dérouler le [scénario de soutenance](12-SCENARIO-DE-DEMONSTRATION.md). Constater la surcharge après saisie VBA puis sa disparition après modification de la limite JSON. Confirmer que la modification JSON affecte aussi les autres fourgons, que TR-106 Annecy conserve son alerte de séquence et que TR-108 Grenoble garde son excès de volume. | Valeurs avant et après, horodatage et origine du lot sur les deux pages. |
| T9 — Remise reproductible | Sur une copie fraîche, tester l’ouverture du classeur, le lancement depuis le terminal et le parcours de la notice sur chaque système. Vérifier le document de choix, l’alignement de l’UML avec le code et l’historique Git. Rejouer la génération avec plus de douze palettes sur un camion et vérifier que chaque identifiant reste consultable dans le plan de dessus, l’inspecteur et le flux. | Inventaire des livrables et résultats de recette macOS et Windows. |

## Valeurs témoins à 14 h

| Tournée | Poids | Volume | Contrôle |
|---|---:|---:|---|
| Mâcon `TR-101` | 2 250 / 3 000 kg (75 %) | 7,8 / 16 m³ (48,8 %) | Conforme, parti à 08:20, 5 chargées |
| Saint-Étienne `TR-102` | 7 060 / 8 000 kg (88,2 %) | 26,4 / 32 m³ (82,5 %) | Palettes manquantes au départ (`PL-080`), parti à 10:45 |
| Valence `TR-103` | 1 970 / 3 000 kg (65,7 %) | 6,9 / 16 m³ (43,1 %) | Conforme, parti à 11:30, 4 chargées |
| Chambéry `TR-104` | 7 500 / 8 000 kg (93,8 %) | 25,7 / 32 m³ (80,3 %) | Seuil atteint (vigilance), parti à 13:25, 11 chargées |
| Dijon `TR-105` | 3 120 / 3 000 kg (104 %) | 13,4 / 16 m³ (83,8 %) | Surcharge, 4 chargées et 2 prévues |
| Annecy `TR-106` | 5 400 / 8 000 kg (67,5 %) | 19,5 / 32 m³ (60,9 %) | Séquence incorrecte (4, 3, 4, 3, 2, 2, 1, 1, 1), 5 chargées et 4 prévues |
| Clermont-Ferrand `TR-107` | 7 280 / 8 000 kg (91 %) | 23,9 / 32 m³ (74,7 %) | Seuil atteint, 3 chargées et 7 prévues |
| Grenoble `TR-108` | 2 220 / 3 000 kg (74 %) | 16,8 / 16 m³ (105 %) | Excès de volume, 2 chargées et 5 prévues |
| Bourg-en-Bresse `TR-109` | 6 480 / 8 000 kg (81 %) | 23,4 / 32 m³ (73,1 %) | Conforme, 12 palettes prévues |
| Vienne `TR-110` | 2 330 / 3 000 kg (77,7 %) | 8,8 / 16 m³ (55 %) | Conforme, 5 palettes prévues |

Trois palettes restent à quai non affectées : `PL-080`, `PL-081` et `PL-082`. Le tableau de bord affiche **81,8 %** de charge moyenne, **6** camions en alerte, **17** palettes prêtes et **2** départs imminents. Les 82 cartes du flux se répartissent en 3 en attente, 17 affectées, 9 en chargement et 53 à contrôler. Les contrôles prioritaires placent TR-102, TR-105 puis TR-108 (priorité 1), TR-106 (priorité 2), TR-104 puis TR-107 (priorité 3), enfin TR-101, TR-103, TR-109 et TR-110 (priorité 4, par heure de départ).
