# Arbitrage portfolio

Estimations en heures de binôme après le socle, par lot de fonctions liées, hors aléas. Notes de 1 à 3 pour intérêt pédagogique, impact visuel et complexité croissante. Les contrôles poids/volume, le flux et les KPI de base restent obligatoires.

| Lot | Pédagogie | Visuel | Complexité | h | Dépendance ou décision |
|---|---:|---:|---:|---:|---|
| P1 attendus, chargés, reste, départs prêts et synthèse du jour | 3 | 2 | 2 | 2–4 | Manifeste et clôture |
| P1 retards, alertes critiques et notifications | 3 | 2 | 2 | 2–3 | Dates et gravité validées |
| P1 recherche instantanée, filtres et priorités | 2 | 2 | 1 | 2–3 | Cartes et ordre métier |
| P1 activité, historique et annulation | 3 | 1 | 3 | 4–7 | Journal avant/après dans Excel |
| P1 démonstration, restauration des données fictives | 2 | 1 | 1 | 1–2 | Copie isolée du classeur |
| P1 contrôle des incompatibilités | 3 | 1 | 2 | 3–4 | Destination palette et matrice des arrêts |
| P1 persistance, import Excel et aller-retour CSV | 3 | 1 | 2 | 3–5 | Export imposé, réimport optionnel |
| P2 graphiques interactifs et sélection | 2 | 3 | 1 | 1–2 | Extension du sélecteur existant |
| P2 vue de dessus, places libres et anomalies | 3 | 3 | 2 | 3–5 | Plan coté et coordonnées |
| P2 scanner simulé et confirmation de chargement | 2 | 3 | 1 | 2–3 | Champ ID et événement clavier |
| P2 documents PDF | 2 | 2 | 2 | 2–4 | Impression Excel ou CSS |
| P2 raccourcis, recherche globale Ctrl/Cmd+K et plein écran | 1 | 2 | 2 | 2–3 | Focus et prise en charge navigateur |
| P2 thème clair et navigation rétractable | 1 | 2 | 1 | 2–3 | Variables CSS et contrastes |
| P3 remorque proportionnelle, isométrie, rotation, zoom, déplacement et parois | 2 | 3 | 3 | 8–14 | Dimensions fiables et moteur local |
| P3 palette sélectionnable, couleurs par destination, survol et animation de pose/retrait | 2 | 3 | 3 | 5–9 | Identifiants, scène et mouvement réduit |
| P3 simulation, capacité, collisions et remise à zéro | 3 | 3 | 3 | 6–10 | Boîtes englobantes et copie réversible |
| P3 affectation automatique, séquence et comparaison expliquée | 3 | 2 | 3 | 6–12 | Contraintes et objectif définis |

Première expérimentation recommandée après recette, trier les palettes par encombrement décroissant puis choisir parmi les tournées compatibles celle laissant le moins de capacité normalisée inutilisée. Réordonner selon la tournée et afficher pour chaque refus le poids, le volume ou la destination en cause. Comparer nombre de palettes placées et taux aux choix manuels sur les mêmes données. Cette heuristique ne prouve aucun optimum. Une recherche exhaustive sur de petits jeux peut certifier le meilleur résultat pour un objectif et des contraintes explicitement modélisés. Conserver le SVG hors connexion si la 3D échoue. Aucune simulation ne certifie la sécurité du transport.
