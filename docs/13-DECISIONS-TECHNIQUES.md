# Document de choix • version 1

| Décision | Motif et compromis | Réexamen |
|---|---|---|
| Excel .xlsm et deux formulaires | Exigence, feuilles faciles à examiner, classeur binaire difficile à comparer. Exporter aussi les sources | Recette sur les postes Excel cibles |
| CSV UTF-8 et JSON | Table plate lisible dans Excel, JSON adapté aux limites imbriquées. Un JSON d'échange demanderait un sérialiseur VBA | Plusieurs tournées par palette |
| Python standard, dataclasses et Decimal | Classes visibles à l'oral, décimales fiables sans installation. Tri par pose simple à tester | Volumes importants ou contraintes combinées |
| Templates, CSS, JS local et SVG | Deux fichiers transportables sans serveur. React, TypeScript, Vite et bibliothèques de composants ajouteraient compilation et dépendances pour un sélecteur | Édition interactive après TP4 |
| Pas de SQLite ni IndexedDB | Excel assure la persistance cible, les vues restent des instantanés partageables | Historique multi-utilisateur |
| Mermaid et Git | Diagramme textuel révisable, versions explicites, historique du binôme | Export UML final |
| Ruff, unittest et Node | Style automatisé, cas métier isolés et JS testable sans paquet. Contrôle réel navigateur distinct | Poste de recette |
| Douze positions graphiques et tons de badge dans le rendu | Limite du dessin SVG et présentation, sans effet sur les capacités ni les contrôles. Au-delà de douze palettes, le plan de dessus reste exhaustif | Nouveau schéma ou charte visuelle |

Le choix d'une horloge fixe rend les exemples reproductibles. Remplacer par une date de service avant le suivi multi-jours. Consigner après validation TP1 les éventuelles divergences client et traduire chaque changement en test.

Les deux lanceurs partagent le même point d’entrée Python. Le CSV constitue l’échange de référence de la soutenance. La lecture directe du XLSM permet de vérifier les cellules enregistrées lors d’un diagnostic. Le dossier HTML est diffusable sous forme de deux fichiers autonomes.
