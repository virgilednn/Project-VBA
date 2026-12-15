# État de la livraison

Le classeur de livraison est [data/LOADFLOW.xlsm](../data/LOADFLOW.xlsm). Le jeu témoin contient 17 palettes. Les deux pages sont dans [web_output/](../web_output/). La [notice](../README.md) couvre les deux lanceurs et la [recette](10-PLAN-DE-TESTS.md) décrit les vérifications à rejouer.

| Vérification | Résultat observé |
|---|---|
| Excel macOS 16.115.2 | Ouverture des deux UserForms, retour à la fiche depuis le contrôle, refus du poids nul, modification de PL-011, export depuis le formulaire |
| Chaîne Excel → CSV → HTML | Recette à 800 kg : l’export issu d’Excel contient 17 palettes et 800 kg pour PL-011. Python calcule Dijon à 2 910 kg, soit 97 %, et affiche la vigilance dans les deux pages |
| Projet VBA | Les deux objets UserForm ont été reconstruits. Audit statique : les cinq sources de maintenance correspondent au code embarqué du classeur |
| Python | 33 tests réussis, 7 tests Node réussis, contrôles Ruff check et format réussis |
| Navigateur macOS | Chromium headless : navigation croisée, sélection clavier, plan, filtres et absence de requête externe vérifiés à 1440×900, 1024×768, 768×1024 et 390×844 ; revue visuelle humaine à confirmer |
| Excel Windows | Recette native à exécuter. Le lanceur Windows et les branches VBA Windows sont fournis |
| Soutenance | Faire valider les conventions de tournée et répartir la démonstration entre les deux membres du binôme |

La version de référence garde PL-011 à 980 kg et Dijon en surcharge à 103 %. La modification à 800 kg a servi à la recette. Le scénario de six minutes prévoit également un changement de plafond dans le JSON.

## Causes et corrections du VBA

- Le classeur d’origine associait des flux de formulaire fabriqués manuellement à plusieurs références MSForms, dont une référence de cache locale. Excel Mac échouait à charger le projet quand les deux formulaires étaient présents. Les objets de formulaire ont été recréés à partir d’un projet qui s’ouvrait dans Excel, avec une seule référence MSForms et les sources UTF-8 transcrites dans la page de code du classeur. [Structure des objets de formulaire](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-ovba/f614ae64-1b3d-47be-a166-0e10b8230026) · [Outil de reconstruction et recette Excel](https://github.com/WilliamSmithEdward/pyOpenVBA/issues/15)
- Sur le dossier local accentué, Excel trouvait le CSV et demandait l’autorisation. Les commandes de fichier VBA échouaient ensuite à l’ouvrir ou à le remplacer. La voie Mac transmet les lignes préparées par VBA au moteur d’enregistrement d’Excel, qui a produit le CSV attendu au même emplacement. [Accès fichier dans Excel Mac](https://learn.microsoft.com/en-us/office/vba/office-mac/grantaccesstomultiplefiles)
