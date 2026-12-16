# Historique

## 2026-12-16 • Identité visuelle et recherche persistante

- Logo LOADFLOW retravaillé et emplacement dédié au logo de l’ENIM dans la barre latérale, intégré en data URI pour les pages hors connexion.
- Recherche et filtres du flux conservés dans le fragment d’URL après rechargement automatique, sans stockage navigateur.
- Refonte de la scène 3D (châssis, roues, cabine détaillée, caisse, palettes réalistes) et de la vue isométrique, désormais alignée sur les thèmes clair et sombre.

## 2026-12-16 • Jeu de données d’entreprise réaliste

- Jeu fictif DistriRhône porté à 82 palettes, 10 tournées et 3 palettes à quai, avec départs passés et à venir, surcharge poids, excès de volume, séquence incorrecte, vigilance et palette manquante au départ.
- Classeur `LOADFLOW.xlsm`, CSV et `config.json` synchronisés ; tests et documentation réalignés (47 tests Python, 10 tests Node).
- Mode `--watch` : surveille le CSV, le classeur, `config.json` et les modèles, puis régénère les pages au changement ; la page se recharge au retour dans le navigateur, avec rechargement périodique optionnel `--reload N` (suspendu à la première interaction) et désactivation `--reload 0`. Les lanceurs macOS et Windows démarrent directement la surveillance. Lecture Excel normalisée contre le bruit flottant.

## 2026-12-15 • Consolidation P0 et versionnage

- Versionnage du socle complet en commits ciblés, exclusion des fichiers locaux et de l’ancienne copie de classeur.
- Couverture étendue à 33 tests Python et 7 tests Node ; contrôles Ruff check et format réussis.
- Focus clavier du plan et navigation croisée fiabilisés ; messages de lecture Excel clarifiés.
- Audits statiques VBA/lanceurs et conformité ; matrice, état du projet, parcours, UML et décisions alignés.

## 2026-12-15 • Chaîne Excel et recette

- Deux UserForms intégrés au classeur, navigation, validation des saisies et export CSV. Recette de modification et d’export dans Excel sur macOS.
- Deux lanceurs, publication des deux pages hors connexion, contrôles prioritaires, manifeste optionnel et lecture directe du classeur pour le diagnostic.
- Notice, UML, matrice et scénario de soutenance actualisés. Recette Excel Windows ouverte.

## 2026-12-15 • Phase 0

- Cadrage du sujet 12, matrice, choix techniques et planning du binôme.
- Exemple Python paramétré sur CSV fictif. Génération des deux vues, logo, camion SVG et sélection locale.
- Contrôles automatisés des calculs, du format du code et du changement de camion. Saisie Excel et recette navigateur encore ouvertes.
