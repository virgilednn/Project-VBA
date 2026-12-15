# Architecture locale

```mermaid
flowchart LR
  A[UserForms Affectation et Contrôle] <--> B[Feuilles Excel]
  B -->|export du registre| C[CSV]
  C --> D[Python • domaine]
  E[config.json] --> D
  D --> F[Renderer]
  G[ui • modèles locaux] --> F
  F --> H[Flux HTML]
  F --> I[Tableau HTML]
  H <--> I
```

- `data/LOADFLOW.xlsm` contient les feuilles et les formulaires. `vba/` conserve le code de maintenance. Excel garde les saisies. Le CSV témoin permet de rejouer les contrôles sans lancer Excel.
- `loadflow/__main__.py` résout les chemins relativement au JSON et orchestre la génération. Il valide les chemins et prépare les deux sorties avant de remplacer les pages précédentes. L’option `--excel` lit directement le registre enregistré pour le diagnostic.
- domain.py lit le contrat CSV et porte les objets, contrôles et agrégations testables sans interface. La recherche parcourt les palettes pour chaque camion puis trie chaque groupe. Coût O(C × P + P log P) pour C camions et P palettes. Indexer par camion si le jeu grandit.
- render.py échappe les champs et injecte le résultat dans les modèles. ui/truck.svg porte la géométrie, view.js gère la sélection, la navigation et les filtres à partir des états fournis par Python. Aucun appel réseau, stockage navigateur ou calcul métier côté client.
- web_output contient les deux livrables régénérables. tests vérifie le domaine et les sorties dans un dossier temporaire. Une éventuelle 3D consommera les mêmes affectations calculées.
