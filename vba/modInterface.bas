Option Explicit

' Options de filtre réservées, distinctes des identifiants ASCII de tournée.
Public Const FILTRE_TOUS As String = "Toutes les tournées"
Public Const FILTRE_QUAI As String = "À quai"

Public Sub OuvrirLOADFLOW()
    If Not AfficherFormulaires(vbNullString) Then OuvrirSaisieGuidee
End Sub

Public Sub OuvrirPaletteLOADFLOW(ByVal code As String)
    If Not AfficherFormulaires(code) Then OuvrirPaletteGuidee code
End Sub

Private Function AfficherFormulaires(ByVal code As String) As Boolean
    Dim affectation As frmAffectation
    Dim palette As String
    Dim diagnostic As String

    On Error GoTo Echec
    Set affectation = New frmAffectation
    Load affectation
    If Len(code) > 0 Then affectation.ChoisirPalette code

    Do
        affectation.VersControle = False
        affectation.Show vbModal
        If Not affectation.VersControle Then Exit Do

        palette = AfficherControle()
        If Len(palette) > 0 Then affectation.ChoisirPalette palette
    Loop

    Unload affectation
    AfficherFormulaires = True
    Exit Function

Echec:
    diagnostic = Err.Description
    On Error Resume Next
    If Not affectation Is Nothing Then Unload affectation
    On Error GoTo 0
    MsgBox "Formulaire indisponible sur cette installation d'Excel." & vbCrLf & _
           diagnostic & vbCrLf & "La saisie guidée va s'ouvrir.", vbExclamation, "LOADFLOW"
End Function

Private Function AfficherControle() As String
    Dim controle As frmControle
    Dim diagnostic As String

    On Error GoTo Echec
    Set controle = New frmControle
    Load controle
    controle.Show vbModal
    AfficherControle = controle.PaletteChoisie
    Unload controle
    Exit Function

Echec:
    diagnostic = Err.Description
    On Error Resume Next
    If Not controle Is Nothing Then Unload controle
    On Error GoTo 0
    MsgBox "Contrôle indisponible." & vbCrLf & diagnostic, vbExclamation, "LOADFLOW"
End Function

Public Sub ChargerTournees(ByVal feuille As Worksheet, ByVal liste As Object, ByVal filtre As Boolean)
    Dim ligne As Long
    Dim code As String

    liste.Clear
    If filtre Then liste.AddItem FILTRE_TOUS
    liste.AddItem FILTRE_QUAI
    For ligne = PREMIERE_TOURNEE To DerniereLigneTournees(feuille)
        code = TexteCellule(feuille.Cells(ligne, 2).Value2)
        If IdentifiantValide(code) Then
            If LigneTournee(code, feuille, vbTextCompare) = ligne Then liste.AddItem code
        End If
    Next ligne
    liste.ListIndex = 0
End Sub

Public Sub PlacerControle(ByVal controle As Object, ByVal gauche As Single, _
                          ByVal haut As Single, ByVal largeur As Single, ByVal hauteur As Single)
    controle.Move gauche, haut, largeur, hauteur
End Sub

Public Sub OuvrirSaisieGuidee()
    Dim code As String
    Dim invitation As String

    invitation = "Identifiant de la palette à modifier ou à ajouter (ex. PL-011)."
    Do
        code = Trim$(VBA.InputBox(invitation, "LOADFLOW - Saisie"))
        If Len(code) = 0 Then Exit Sub
        If IdentifiantValide(code) Then Exit Do
        invitation = "Identifiant invalide. Utilisez des lettres, chiffres, tirets ou soulignés."
    Loop
    OuvrirPaletteGuidee code
End Sub

Private Sub OuvrirPaletteGuidee(ByVal code As String)
    Dim feuille As Worksheet
    Dim tournees As Worksheet
    Dim valeurs As Variant
    Dim precedent As String
    Dim ligne As Long
    Dim saisie As String
    Dim proposition As String
    Dim diagnostic As String
    Dim invitation As String
    Dim titre As String

    On Error GoTo Echec
    code = Trim$(code)
    If Not IdentifiantValide(code) Then
        MsgBox "Identifiant de palette invalide.", vbExclamation, "LOADFLOW"
        Exit Sub
    End If

    Set feuille = ThisWorkbook.Worksheets("Palettes")
    Set tournees = ThisWorkbook.Worksheets("Tournees")
    ligne = LignePalette(code, feuille)
    If ligne > 0 Then
        valeurs = LirePalette(feuille, ligne)
        precedent = CStr(valeurs(1, 1))
        titre = "LOADFLOW - Modifier " & precedent
        proposition = ResumeSaisie(valeurs)
    Else
        ReDim valeurs(1 To 1, 1 To 7)
        valeurs(1, 1) = code
        titre = "LOADFLOW - Ajouter " & code
        proposition = ";;;;1;0"
    End If

    invitation = "Camion ; kg ; m3 ; rang de pose ; arrêt ; chargée (0 ou 1)" & vbCrLf & _
                 "À quai : laissez le camion et le rang vides, puis indiquez 0." & vbCrLf & _
                 "Exemple à quai : ;980;4;;1;0" & vbCrLf & ReferencesTournees(tournees)
    Do
        saisie = VBA.InputBox(invitation & diagnostic, titre, proposition)
        If Len(saisie) = 0 Then Exit Sub
        proposition = saisie
        diagnostic = DecoderLigne(saisie, valeurs, tournees)
        If Len(diagnostic) = 0 Then Exit Do
        diagnostic = vbCrLf & vbCrLf & diagnostic
    Loop

    If MsgBox("Enregistrer la palette " & CStr(valeurs(1, 1)) & " ?" & vbCrLf & _
              ResumeSaisie(valeurs), vbYesNo Or vbDefaultButton2 Or vbQuestion, titre) <> vbYes Then Exit Sub

    EcrirePalette feuille, tournees, precedent, valeurs
    If MsgBox("Palette mise à jour dans la feuille. Pensez à enregistrer le classeur." & vbCrLf & _
              "Exporter le registre complet maintenant ?", vbYesNo Or vbDefaultButton2 Or vbQuestion, _
              "LOADFLOW") = vbYes Then ExporterLOADFLOW
    Exit Sub

Echec:
    MsgBox Err.Description, vbExclamation, "LOADFLOW"
End Sub

Private Function ReferencesTournees(ByVal feuille As Worksheet) As String
    Const LIMITE_AFFICHAGE As Long = 180
    Dim ligne As Long
    Dim code As String
    Dim liste As String

    For ligne = PREMIERE_TOURNEE To DerniereLigneTournees(feuille)
        code = TexteCellule(feuille.Cells(ligne, 2).Value2)
        If IdentifiantValide(code) Then
            If Len(liste) + Len(code) > LIMITE_AFFICHAGE Then
                liste = liste & ", ..."
                Exit For
            End If
            If Len(liste) > 0 Then liste = liste & ", "
            liste = liste & code
        End If
    Next ligne
    If Len(liste) > 0 Then
        ReferencesTournees = "Camions de la feuille Tournees : " & liste
    Else
        ReferencesTournees = "Aucun code camion dans la feuille Tournees."
    End If
End Function

Private Function ResumeSaisie(ByRef valeurs As Variant) As String
    Dim i As Long
    For i = 2 To 7
        If i > 2 Then ResumeSaisie = ResumeSaisie & ";"
        ResumeSaisie = ResumeSaisie & TexteCellule(valeurs(1, i))
    Next i
End Function

Private Function DecoderLigne(ByVal saisie As String, ByRef valeurs As Variant, _
                              ByVal tournees As Worksheet) As String
    Dim champs() As String
    Dim code As String
    Dim ligne As Long
    Dim mesure As Double
    Dim entier As Long

    DecoderLigne = "Saisissez les six champs séparés par des points-virgules."
    champs = Split(saisie, ";")
    If UBound(champs) <> 5 Then Exit Function

    code = Trim$(champs(0))
    If Len(code) > 0 Then
        ligne = LigneTournee(code, tournees)
        If ligne = 0 Then ligne = LigneTournee(code, tournees, vbTextCompare)
        If ligne = 0 Then
            DecoderLigne = "Choisissez un code camion de la feuille Tournees."
            Exit Function
        End If
        code = CStr(tournees.Cells(ligne, 2).Value2)
    End If
    valeurs(1, 2) = code

    DecoderLigne = "Le poids (kg) doit être un nombre positif."
    If Not LireMesure(champs(1), mesure) Then Exit Function
    valeurs(1, 3) = mesure
    DecoderLigne = "Le volume (m3) doit être un nombre positif."
    If Not LireMesure(champs(2), mesure) Then Exit Function
    valeurs(1, 4) = mesure

    valeurs(1, 5) = Empty
    If Len(Trim$(champs(3))) > 0 Then
        DecoderLigne = "Le rang de pose doit être un entier positif."
        If Not LireEntier(champs(3), entier) Then Exit Function
        valeurs(1, 5) = entier
    End If
    DecoderLigne = "L'arrêt de livraison doit être un entier positif."
    If Not LireEntier(champs(4), entier) Then Exit Function
    valeurs(1, 6) = entier

    DecoderLigne = "Le chargement doit valoir 0 ou 1."
    Select Case Trim$(champs(5))
        Case "0"
            valeurs(1, 7) = 0
        Case "1"
            valeurs(1, 7) = 1
        Case Else
            Exit Function
    End Select
    DecoderLigne = ErreurPalette(valeurs, tournees)
End Function

Public Sub ExporterLOADFLOW()
    Dim reglages As Worksheet
    Dim chemin As String

    On Error GoTo Echec
    Set reglages = ThisWorkbook.Worksheets("Parametres")
    chemin = CheminCSV(ThisWorkbook, CStr(reglages.Range("C6").Value2))
    ExporterCSV ThisWorkbook.Worksheets("Palettes"), ThisWorkbook.Worksheets("Tournees"), _
                chemin, CStr(reglages.Range("C7").Value2)
    Exit Sub

Echec:
    MsgBox Err.Description, vbExclamation, "Export LOADFLOW"
End Sub
