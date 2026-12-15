# Plan de développement

Chaque ligne comporte une preuve à montrer au binôme. Les plages REQ renvoient au document 14. Les durées sont estimatives. Les noms de fichiers futurs expriment des propositions.

| Phase et effort | Prérequis | Objectif, tâches et fichiers | REQ | Risque | Validation et résultat visible | Commit recommandé |
|---|---|---|---|---|---|---|
| 0 • 2–3 h de cadrage | Sujet disponible | Extraire les exigences, établir docs, initialiser loadflow, ui et tests, générer web_output | 001, 010–012, 026–029, 033, 049–050 | Confondre démo et remise | Rejouer le CSV, parcourir deux sorties et consigner les essais bloqués | chore: initialize LOADFLOW project architecture and design foundation |
| 1 • 1–2 h | 0 et arbitrages TP1 | Figer conventions, références et cas limites dans config.json, data, domain.py et tests | 013–017, 042–048 | Ordre inversé | Un exemple contradictoire expliqué et testé dans chaque sens | test: fixer le contrat et les limites |
| 2 • 3–5 h | 1 et éditeur VBA | Créer data/LOADFLOW.xlsm, feuilles, deux .frm, modExpedition.bas, événements, mise à jour et export | 003–009, 034 | Encodage et compatibilité Mac | Modifier puis relire une palette dans Excel et Python | feat: relier la saisie Excel au CSV |
| 3 • 2–3 h | Export 2 | Finaliser contrôles et tri, intégrer render.py, ui et web_output, actualiser UML 05 | 010–032, 035, 038 | Divergence des vues | Une modification Excel et une modification JSON visibles au bon endroit | feat: prioriser les contrôles des tournées |
| 4 • 1–2 h puis 3–5 h en extension | 3 | Tester sélection, clavier et détails de pose dans ui et tests, ajouter ensuite un plan coté | 019, 024, 049–050 | Confusion entre dessin et capacité | Correspondance des ID et des rangs contrôlée sur deux départs | feat: inspecter une tournée au clavier |
| 8 • 3–4 h | 1–4 scolaires | Réserver 1–2 h à T1–T9 et aux anomalies, 1 h à README, UML et notice, 1 h à la répétition | 001–041 | Dépendance au poste | Répétition croisée hors connexion et copie propre testée | docs: préparer la remise et la soutenance |
| 5 • 12–20 h | 8, dimensions et plan 2D | Prototyper ui/scene, caméra, parois, palette sélectionnable, réinitialisation | 051 | Coût graphique | Revenir en 2D sans perdre une affectation | feat: explorer une remorque en 3D |
| 6 • 6–12 h | 8, règles validées | Créer loadflow/scenarios.py et tests de comparaison, expliquer les refus | 052 | Faux optimum | Présenter deux affectations et les écarts mesurés | feat: comparer les scénarios expliqués |
| 7 • 10–18 h | 8 et choix produit | Sélectionner un lot de 09, étendre vba et ui, journaliser et tester la restauration | 053 | Dispersion | Scanner une référence fictive et rétablir les données | feat: tracer les opérations de quai |
