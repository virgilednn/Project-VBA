# Périmètre TP2

Prévoir LOADFLOW.xlsm, feuilles Palettes, Tournees et Parametres, formulaires frmAffectation et frmControle et module modExpedition. Exporter les sources .bas et .frm avec les ressources .frx nécessaires. Tester sur le poste de soutenance. Aucun classeur livré en phase 0.

Signatures proposées pour le module standard, toutes avec arguments typés.

- Function EstMesureValide(ByVal valeur As Double) As Boolean
- Function LignePalette(ByVal code As String, ByVal feuille As Worksheet) As Long
- Function RangValide(ByVal rang As Long) As Boolean
- Sub ChargerTournees(ByVal feuille As Worksheet, ByVal liste As Object)
- Sub EcrirePalette(ByVal feuille As Worksheet, ByVal ligne As Long, ByVal valeurs As Variant)
- Sub ExporterCSV(ByVal feuille As Worksheet, ByVal chemin As String)

Initialize charge les références, Change filtre, AfterUpdate contrôle et Click enregistre ou ouvre le contrôle. Prévoir Option Explicit, commentaires et gestion de l'annulation. Le format d'échange est dans le document 05.
