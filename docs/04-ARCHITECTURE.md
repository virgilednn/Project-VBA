# Architecture locale

```mermaid
flowchart LR
  A[UserForms prévus] <--> B[Feuilles Excel prévues]
  B -->|export prévu| C[CSV]
  C --> D[Python • domaine]
  E[config.json] --> D
  D --> F[Renderer]
  G[ui • modèles locaux] --> F
  F --> H[Flux HTML]
  F --> I[Tableau HTML]
  H <--> I
```

- vba accueillera le classeur et ses sources exportées. Excel sera le support persistant. Le CSV actuel remplace uniquement l'export pour les essais.
- loadflow/__main__.py résout les chemins relativement au JSON et orchestre la génération. Utiliser uniquement une configuration et des modèles de confiance, les chemins déterminent où écrire.
- domain.py lit le contrat CSV et porte les objets, contrôles et agrégations testables sans interface. La recherche parcourt les palettes pour chaque camion puis trie chaque groupe. Coût O(C × P + P log P) pour C camions et P palettes. Indexer par camion si le jeu grandit.
- render.py échappe les champs et injecte le résultat dans les modèles. ui/truck.svg porte la géométrie, view.js ne fait que sélectionner un panneau. Aucun appel réseau, stockage navigateur ou calcul métier côté client.
- web_output contient les deux livrables régénérables. tests vérifie le domaine et les sorties dans un dossier temporaire. Une éventuelle 3D consommera les mêmes affectations calculées.
