# LOADFLOW dans Excel

Ouvre [LOADFLOW.xlsm](../data/LOADFLOW.xlsm) depuis Excel de bureau. Travaille sur une copie locale du dossier de projet. Le classeur contient les feuilles, les modules et deux UserForms. Le parcours de démonstration utilise les macros autorisées pour cette copie du classeur.

## Saisir, contrôler et exporter

1. Dans **Palettes**, double-clique sur une cellule de la ligne à modifier. Pour créer une palette ou en chercher une par son identifiant, lance **Développeur → Macros → OuvrirLOADFLOW**.
2. **Affectation des palettes** charge les références de la feuille **Tournees**. Enregistre une fiche pour écrire dans **Palettes**, puis sauvegarde le classeur. Une palette à quai a un camion et un rang vides, et sa case **Palette chargée** est décochée.
3. **Contrôler et exporter** ouvre le second formulaire. Filtre les lignes, sélectionne une palette et reviens à sa fiche pour corriger ses données. Exporte le registre avant la génération Python. La macro **ExporterLOADFLOW** offre aussi un accès direct à l’export.
4. L’export valide l’intégralité du registre et demande confirmation avant de remplacer le CSV. Sur Mac, sélectionne le CSV indiqué si Excel affiche **Grant File Access**. Le fichier se trouve à côté du classeur dans **data/** avec le nom de **Parametres!C6** et le séparateur de **Parametres!C7**. Relance le lanceur du projet pour calculer les alertes et actualiser les deux pages.

Si Excel signale une erreur à l’ouverture d’un formulaire, la macro propose une saisie guidée. Par exemple, pour une palette à quai, la saisie est `;980;4;;1;0`. La recette des UserForms demande le passage par les deux formulaires.

## Maintenir le classeur

Les fichiers de ce dossier contiennent le code inspectable. Les deux formulaires utilisent des contrôles MSForms créés dans leur événement `Initialize`. Le classeur fournit leurs objets de formulaire et leurs métadonnées. Sur Mac, l’export passe par la commande d’enregistrement d’Excel, qui gère les chemins Unicode. Sur Windows, il prépare le fichier dans le même dossier avant de remplacer l’ancienne version.

1. Travaille sur une copie de **data/LOADFLOW.xlsm** et ouvre **Développeur → Visual Basic**.
2. Pour mettre à jour un module, remplace le contenu du module existant correspondant à [modExpedition.bas](modExpedition.bas) ou [modInterface.bas](modInterface.bas).
3. Pour chaque formulaire existant, ouvre sa fenêtre de code et utilise le contenu de [frmAffectation.frm](frmAffectation.frm) ou [frmControle.frm](frmControle.frm). Pour le double-clic, colle [FeuilPalettes.cls](FeuilPalettes.cls) dans l’objet feuille **Palettes** sous **Microsoft Excel Objects**.
4. Exécute **Débogage → Compiler VBAProject**, sauvegarde en `.xlsm` et rejoue la [recette T2 et T3](../docs/10-PLAN-DE-TESTS.md). La création ou la modification du dessin d’un UserForm passe par l’éditeur de formulaires d’Excel Windows. Garde une copie du classeur avec ces objets.

**Palettes!B:H** correspond à `id;truck;kg;m3;rank;stop;loaded`. **Tournees!B:F** contient le code, le type, la destination, le départ et le quai. Les données commencent en ligne 6. Les codes de tournée de cette feuille sont les mêmes que dans `config.json`. Python calcule les alertes de capacité et de séquence à partir du CSV et du JSON.

Le fichier local `LOADFLOW-test.xlsm` est une ancienne copie d’essai. Ouvre **LOADFLOW.xlsm** pour la recette.
