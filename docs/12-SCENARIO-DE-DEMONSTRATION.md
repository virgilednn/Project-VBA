# Démonstration du binôme

Prévoir six minutes et une copie de travail du projet. Avant le passage, ouvrir `data/LOADFLOW.xlsm` dans Excel de bureau et exécuter une première fois le circuit VBA et Python. Dans le formulaire, ramener `PL-035` à **420 kg**, enregistrer, exporter et générer les pages. Vérifier que `types.Fourgon.kg` vaut **3000** dans `config.json`. Préparer les deux onglets du navigateur et un terminal à la racine du projet.

| Durée | Intervenant | Action et résultat à montrer |
|---|---|---|
| 45 s | A | Présenter le quai d’expédition d’une journée complète : 82 palettes, 10 tournées et 3 palettes à quai. Dans l’état préparé, Dijon est à 2 930 kg, soit 97,7 %, avec une vigilance. |
| 90 s | A | Ouvrir la fiche `PL-035` dans le formulaire d’affectation. Saisir **610 kg** en conservant `TR-105`, 2,5 m³, le rang 5, l’arrêt 1 et l’état non chargé. Enregistrer la fiche, ouvrir le formulaire de contrôle, filtrer Dijon et exporter le CSV. Fermer les formulaires, montrer la ligne sur **Palettes**, puis sauvegarder le classeur. |
| 90 s | B | Lancer `python3 -m loadflow config.json` sur macOS ou `py -3 -m loadflow config.json` sous Windows. Actualiser le tableau de bord, ouvrir Dijon depuis les contrôles prioritaires et expliquer les 3 120 kg sur 3 000 (104 %) et 13,4 m³ sur 16 (83,8 %). Suivre le lien vers le flux, retrouver les six cartes de Dijon en alerte et contrôler la provenance du lot en pied de page. Montrer aussi Saint-Étienne en alerte de palette manquante (`PL-080`) et Chambéry en vigilance. |
| 60 s | B | Porter `types.Fourgon.kg` à **3500** dans le JSON, sauvegarder, relancer et actualiser les deux pages. Dijon passe à 89,1 % et sort des alertes. Les autres fourgons bénéficient de la même limite. Annecy reste en alerte avec les arrêts 4, 3, 4, 3, 2, 2, 1, 1, 1 et Grenoble conserve son excès de volume. |
| 75 s | A et B | A explique comment Excel alimente les listes et comment l’export reprend la ligne modifiée. B explique le calcul des taux, le tri par rang de pose et le cas Annecy. Chacun explique une décision de code et le test qui la vérifie, y compris une suggestion d’IA si elle a été retenue. |

Après la répétition, remettre **3000** dans le JSON, conserver **610 kg** pour `PL-035` dans le classeur et le CSV, puis régénérer. Vérifier les quatre indicateurs du [jeu témoin](10-PLAN-DE-TESTS.md#valeurs-témoins-à-14-h).

Si Excel ou les macros sont indisponibles, montrer le calcul et la navigation à partir du CSV de référence. Présenter cette exécution comme une démonstration partielle, le scénario évalué exigeant la saisie et l’export depuis les UserForms.
