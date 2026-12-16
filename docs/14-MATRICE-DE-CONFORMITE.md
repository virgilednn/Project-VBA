# Matrice de conformité

Les numéros de section renvoient au sujet 12 sauf mention du brief. T1 à T9 sont décrits dans le plan 10. Un test du prototype ne vaut pas validation pédagogique.

ID | Exigence | Source | Priorité | Solution envisagée | Critère d’acceptation | Test associé | Statut
---|---|---|---|---|---|---|---
REQ-001 | TP1 et validation client | §4 TP1 | OBLIGATOIRE · P0 | Cadrage 01 et présentation 12 | Accord sur périmètre, outils et critères | T1 | À valider
REQ-002 | Binôme et maîtrise de l’IA | §1, §3 | OBLIGATOIRE · P0 | Relecture croisée des suggestions | Chaque élève explique un calcul et ses limites | T8 | À faire
REQ-003 | Deux UserForms reliés | §3 VBA | OBLIGATOIRE · P0 | Affectation et contrôle | Navigation aller-retour sans perte | T2 | Vérifié sur Excel Mac
REQ-004 | Événements et saisie guidée | §3 VBA | OBLIGATOIRE · P0 | Initialize, Change, Click, KeyDown, DblClick | Listes filtrées et erreur de poids explicite | T2 | Saisie et refus du poids nul vérifiés sur Excel Mac
REQ-005 | Module standard paramétré | §3 VBA | OBLIGATOIRE · P0 | modExpedition | ≥ 3 Function et ≥ 3 Sub à paramètres typés | T3 | Vérifié dans le source
REQ-006 | Typage et commentaires VBA | §3 VBA | OBLIGATOIRE · P0 | Option Explicit en tête de chaque module et formulaire | Compilation et revue de chaque variable | T3 | Vérifié dans le source, macro exécutée sur Excel Mac
REQ-007 | Lecture Excel vers VBA | Lien 1, §3 | OBLIGATOIRE · P0 | Références et paramètres sur feuilles | Modification visible à la réouverture | T2 | Références chargées sur Excel Mac
REQ-008 | Création et modification VBA vers Excel | Lien 1 | OBLIGATOIRE · P0 | Écriture par identifiant | Correction sans doublon | T2 | Modification vérifiée sur Excel Mac
REQ-009 | Export structuré vers Python | Lien 1 | OBLIGATOIRE · P0 | CSV document 05 | Fichier exporté accepté sans retouche | T2 | Export et lecture vérifiés sur Excel Mac
REQ-010 | Classes Python | §3 Python | OBLIGATOIRE · P0 | Palette, Trip, Renderer | Objets instanciés lors de la génération | T6 | Testé
REQ-011 | PEP 8 et fonctions commentées ≤ 25 lignes | §3 Python | OBLIGATOIRE · P0 | Ruff, docstrings, contrôle AST | Aucune infraction détectée | T5 | Testé ; Ruff check et format réussis
REQ-012 | Lecture de l’échange | Lien 2 | OBLIGATOIRE · P0 | DictReader UTF-8 | 82 lignes de démonstration lues | T4 | Testé
REQ-013 | Paramétrage externe complet | Lien 2, §3 | OBLIGATOIRE · P0 | JSON pour limites, seuil, séquence, horaires, chemins et libellés ; 12 positions et tons de badge relèvent du rendu | Changer les paramètres sans éditer Python ou HTML | T8 | Paramètres métier externalisés
REQ-014 | Contrôle de masse | Contexte, §6 | OBLIGATOIRE · P0 | Somme par camion et limite du type | 3 120 kg sur 3 000 signalent une surcharge (TR-105) | T4 | Testé
REQ-015 | Contrôle de volume | Contexte, §6 | OBLIGATOIRE · P0 | Somme des m³ et plafond du type | 16,8 m³ sur 16 signalent un excès de volume (TR-108) | T4 | Testé
REQ-016 | Cohérence ordre et tournée | Contexte, §6 | OBLIGATOIRE · P0 | Rangs et arrêts triés | 1, 2, 1 signalé dans les deux sens | T4 | Testé
REQ-017 | Cas limites et anomalies | §6 algorithme | OBLIGATOIRE · P0 | Validation et alertes cumulables | Égalité distincte du dépassement et erreurs isolées | T4, T5 | Testé en Python
REQ-018 | Statuts et priorités en Python | Lien 2 | OBLIGATOIRE · P0 | État palette et tri par criticité puis heure | Anomalies critiques en premier | T8 | Testé en Python
REQ-019 | Flux par étapes | Tableau HTML 1 | OBLIGATOIRE · P0 | Quatre colonnes et cartes | Chaque palette apparaît une fois avec ID, camion ou attente, pose, poids et statut | T4, T7 | Vérifié dans Chromium Mac
REQ-020 | Taux moyen de charge | Tableau HTML 2 | OBLIGATOIRE · P0 | Moyenne des taux de masse | 81,8 % sur jeu témoin | T4 | Testé
REQ-021 | Camions en alerte | Tableau HTML 2 | OBLIGATOIRE · P0 | Compter les tournées distinctes | Six tournées en alerte | T4 | Testé
REQ-022 | Palettes prêtes | Tableau HTML 2 | OBLIGATOIRE · P0 | Affectées non chargées hors alerte | 17 prêtes | T4 | Testé
REQ-023 | Départs imminents | Tableau HTML 2 | OBLIGATOIRE · P0 | Fenêtre horaire réglable | Deux départs dans les 45 minutes | T4 | Testé
REQ-024 | Graphique par tournée | Tableau HTML 2 | OBLIGATOIRE · P0 | Jauges masse et volume | 104 % lisible même si la barre est pleine | T7 | Vérifié dans Chromium Mac
REQ-025 | Tableau des contrôles prioritaires | Tableau HTML 2 | OBLIGATOIRE · P0 | Ajouter tri et action au planning | Cause et priorité explicites par ligne | T8 | Vérifié dans Chromium Mac
REQ-026 | Deux HTML distincts générés ensemble | Lien 2 et §5 | OBLIGATOIRE · P0 | Générateur dans web_output | Une commande produit deux sorties | T6 | Testé
REQ-027 | Aucune règle métier côté HTML | Exigences HTML 1 | OBLIGATOIRE · P0 | Domaine Python et JS de sélection | Lecture du script sans calcul de statut ou KPI | T6 | Revu
REQ-028 | Navigation croisée et provenance | Exigences HTML 2 | OBLIGATOIRE · P0 | Liens, date, heure et fichier source | Chaque page donne accès à l’autre et identifie le lot | T6, T7 | Généré
REQ-029 | Partage hors connexion | Exigences HTML 3 | OBLIGATOIRE · P0 | Ressources incorporées | Deux fichiers seuls ouverts sur poste vierge | T7 | Vérifié hors connexion dans Chromium Mac
REQ-030 | Actualisation après nouvelle saisie | Lien 3 | OBLIGATOIRE · P0 | Export puis relance et rechargement | Même alerte dans les deux vues après modification | T8 | Vérifié sur Excel Mac
REQ-031 | Scénario surcharge ou séquence via VBA | Tableau HTML 1 | OBLIGATOIRE · P0 | Modifier PL-035 | Alerte visible dans le flux | T8 | Scénario CSV 610 → 420 couvert par test ; recette Excel à rejouer sur le nouveau jeu
REQ-032 | Scénario changement de configuration | Tableau HTML 2 | OBLIGATOIRE · P0 | Porter la limite à 3 500 kg | TR-105 sans alerte après relance | T8 | Couvert par test de génération à 3 500 kg
REQ-033 | Versionnage et sauvegardes régulières | §3, §6 | OBLIGATOIRE · P0 | Git, commits par jalon et sauvegarde du binôme | Historique explicite et copie récupérable | T9 | Historique Git actualisé par étapes
REQ-034 | Socle TP2 | §4 TP2 | OBLIGATOIRE · P0 | Classeur et contrat de données | Export opérationnel et commit | T2 | Socle vérifié sur Excel Mac
REQ-035 | Chaîne TP3 | §4 TP3 | OBLIGATOIRE · P0 | Intégration et UML avancé | Cas complet rejoué depuis Excel | T8 | Chaîne vérifiée sur Excel Mac
REQ-036 | Consolidation TP4 | §4 TP4 | OBLIGATOIRE · P0 | Recette d’ergonomie, limites et remise | Version stable vérifiée sur poste cible | T9 | Recette Windows ouverte
REQ-037 | Document de choix | §5 | OBLIGATOIRE · P0 | Documents 04, 05 et 13 | Formats, algorithmes et organisation justifiés selon accord TP1 | T9 | Document livré
REQ-038 | Diagramme UML 2.x | §5 | OBLIGATOIRE · P0 | Mermaid document 05 | Classes, attributs, méthodes et relations conformes au code final | T9 | Diagramme actualisé avec les méthodes du code final
REQ-039 | Programme complet versionné | §5 | OBLIGATOIRE · P0 | Classeur, sources, JSON, tests, données et HTML | Exécution depuis copie propre | T9 | Livrables disponibles localement
REQ-040 | Notice opérateur et maintenance | §5 | OBLIGATOIRE · P0 | README et parcours 07 | Un tiers saisit, génère, règle et reprend le code | T9 | Notice livrée
REQ-041 | Démo en direct et questions | §4–6 | OBLIGATOIRE · P0 | Scénario 12 partagé | Chaque élève exécute et explique une modification | T8 | À faire
REQ-042 | Identifiants et références cohérents | Contrat 05 | DÉDUIT · P0 | Unicité et appartenance à trips | Doublon et camion inconnu rejetés | T5 | Testé
REQ-043 | Mesures exploitables | Contrat 05 | DÉDUIT · P0 | Decimal fini strictement positif | Virgule acceptée, zéro et NaN rejetés | T5 | Testé
REQ-044 | Sens de pose et accès | Contexte | À CONFIRMER · P0 | Option reverse_delivery | Faire confirmer un exemple à trois arrêts | T1 | Ouvert
REQ-045 | Unités, limites et seuils | Lien 2 | À CONFIRMER · P0 | kg, m³ et 90 % fictifs | Faire confirmer valeurs et traitement de l’égalité | T1 | Ouvert
REQ-046 | Définitions des KPI et priorités | Tableau HTML 2 | À CONFIRMER · P0 | Conventions 03, journée unique | Faire valider moyenne, blocage et fenêtre | T1 | Ouvert
REQ-047 | Destinations et absences | Contexte | À CONFIRMER · P0 | Référentiel arrêts et manifeste proposés | Décider si une absence ou incompatibilité doit bloquer | T1 | Ouvert
REQ-048 | Temps et poste du TP | §4 | À CONFIRMER · P0 | Tester l’éditeur VBA cible | Confirmer heures et création des formulaires | T1 | Ouvert
REQ-049 | Sélection de camion | Brief §8 | BONUS · P1 | Boutons accessibles | Un seul panneau actif par sélection | T6, T7 | Vérifié dans Chromium Mac
REQ-050 | Camion isométrique | Brief §8 | BONUS · P2 | SVG dynamique | TR-106 affiche 5 chargées, 4 prévues, 3 positions libres | T7 | Vérifié dans Chromium Mac
REQ-051 | Simulation 3D | Brief §3C | BONUS · P3 | Vue facultative avec repli 2D | Sélection et retour à l’état initial sans mutation | T7 | Reporté
REQ-052 | Aide à la décision | Brief §3D | BONUS · P3 | Heuristique expliquée document 09 | Comparer deux scénarios sans prétendre à un optimum | T8 | Reporté
REQ-053 | Extensions opérateur | Brief §3E | BONUS · P3 | Scanner, recherche et historique selon 09 | Retrouver une palette et annuler une action test | T8 | Reporté
