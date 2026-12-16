# État de la livraison

Le classeur de livraison est [data/LOADFLOW.xlsm](../data/LOADFLOW.xlsm). Le jeu témoin contient 82 palettes réparties sur 10 tournées et 3 palettes à quai. Les deux pages sont dans [web_output/](../web_output/). La [notice](../README.md) couvre les deux lanceurs et la [recette](10-PLAN-DE-TESTS.md) décrit les vérifications à rejouer.

| Vérification | Résultat observé |
|---|---|
| Excel macOS 16.115.2 | Formulaires, navigation et export vérifiés sur le jeu précédent ; classeur du jeu à 82 palettes reconstruit en XML avec macros conservées, recette T2 à rejouer dans Excel |
| Chaîne Excel → CSV → HTML | Équivalence CSV/classeur vérifiée sur 82 palettes ; scénario CSV 610 → 420 kg : Dijon passe à 2 930 kg (97,7 %) et reste en vigilance |
| Projet VBA | Les deux objets UserForm ont été reconstruits. Audit statique : les cinq sources de maintenance correspondent au code embarqué du classeur |
| Python | 50 tests réussis, 10 tests Node réussis, contrôles Ruff check et format réussis |
| Surveillance | Mode `--watch` (CSV et classeur, `config.json` et modèles) avec rechargement navigateur au retour dans l’onglet, rechargement périodique optionnel `--reload N` et désactivation `--reload 0` ; lanceurs macOS et Windows en mode surveillance |
| Navigateur macOS | Chromium headless : navigation croisée, sélection clavier, plan, filtres et absence de requête externe vérifiés à 1440×900, 1024×768, 768×1024 et 390×844 ; revue visuelle humaine à confirmer |
| Excel Windows | Recette native à exécuter. Le lanceur Windows et les branches VBA Windows sont fournis |
| Soutenance | Faire valider les conventions de tournée et répartir la démonstration entre les deux membres du binôme |

La version de référence garde PL-035 à 610 kg et Dijon en surcharge à 104 %. La modification à 420 kg a servi à la recette. Le scénario de six minutes prévoit également un changement de plafond dans le JSON.

## Causes et corrections du VBA

- Le classeur d’origine associait des flux de formulaire fabriqués manuellement à plusieurs références MSForms, dont une référence de cache locale. Excel Mac échouait à charger le projet quand les deux formulaires étaient présents. Les objets de formulaire ont été recréés à partir d’un projet qui s’ouvrait dans Excel, avec une seule référence MSForms et les sources UTF-8 transcrites dans la page de code du classeur. [Structure des objets de formulaire](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-ovba/f614ae64-1b3d-47be-a166-0e10b8230026) · [Outil de reconstruction et recette Excel](https://github.com/WilliamSmithEdward/pyOpenVBA/issues/15)
- Sur le dossier local accentué, Excel trouvait le CSV et demandait l’autorisation. Les commandes de fichier VBA échouaient ensuite à l’ouvrir ou à le remplacer. La voie Mac transmet les lignes préparées par VBA au moteur d’enregistrement d’Excel, qui a produit le CSV attendu au même emplacement. [Accès fichier dans Excel Mac](https://learn.microsoft.com/en-us/office/vba/office-mac/grantaccesstomultiplefiles)
