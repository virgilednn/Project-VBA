Option Explicit

Public PaletteChoisie As String

Private WithEvents cboFiltre As MSForms.ComboBox
Private WithEvents txtRecherche As MSForms.TextBox
Private WithEvents lstPalettes As MSForms.ListBox
Private WithEvents cmdModifier As MSForms.CommandButton
Private WithEvents cmdExporter As MSForms.CommandButton
Private WithEvents cmdRetour As MSForms.CommandButton
Private lblBilan As MSForms.Label
Private lblMessage As MSForms.Label
Private mChargement As Boolean

Private Sub UserForm_Initialize()
    Me.Caption = "LOADFLOW | Contrôle des expéditions"
    Me.Width = 591
    Me.Height = 403
    mChargement = True

    Etiquette "lblFiltre", "Tournée", 16, 13, 184, 15
    Set cboFiltre = Me.Controls.Add("Forms.ComboBox.1", "cboFiltre")
    PlacerControle cboFiltre, 16, 29, 184, 21
    cboFiltre.Style = fmStyleDropDownList

    Etiquette "lblRecherche", "Rechercher un identifiant", 212, 13, 345, 15
    Set txtRecherche = Me.Controls.Add("Forms.TextBox.1", "txtRecherche")
    PlacerControle txtRecherche, 212, 29, 345, 21

    Set lblBilan = Etiquette("lblBilan", vbNullString, 16, 59, 541, 20)
    lblBilan.Font.Bold = True

    Etiquette "lblCode", "Identifiant", 18, 83, 91, 14
    Etiquette "lblCamion", "Tournée", 113, 83, 84, 14
    Etiquette "lblPoids", "Poids (kg)", 202, 83, 77, 14
    Etiquette "lblVolume", "Volume (m3)", 283, 83, 75, 14
    Etiquette "lblRang", "Rang", 362, 83, 56, 14
    Etiquette "lblArret", "Arrêt", 420, 83, 62, 14
    Etiquette "lblChargee", "Chargée", 485, 83, 58, 14

    Set lstPalettes = Me.Controls.Add("Forms.ListBox.1", "lstPalettes")
    PlacerControle lstPalettes, 16, 100, 541, 169
    lstPalettes.ColumnCount = 7
    lstPalettes.ColumnWidths = "95;89;81;79;58;65;58"
    lstPalettes.IntegralHeight = False

    Set lblMessage = Etiquette("lblMessage", vbNullString, 16, 281, 541, 29)
    lblMessage.WordWrap = True
    Set cmdModifier = Bouton("cmdModifier", "Modifier la sélection", 16, 319, 175)
    Set cmdExporter = Bouton("cmdExporter", "Exporter le CSV complet", 199, 319, 175)
    Set cmdRetour = Bouton("cmdRetour", "Retour à l'affectation", 382, 319, 175)
    cmdRetour.Cancel = True

    ChargerTournees ThisWorkbook.Worksheets("Tournees"), cboFiltre, True
    mChargement = False
    Rafraichir
End Sub

Private Function Etiquette(ByVal nom As String, ByVal titre As String, ByVal gauche As Single, _
                           ByVal haut As Single, ByVal largeur As Single, _
                           ByVal hauteur As Single) As MSForms.Label
    Set Etiquette = Me.Controls.Add("Forms.Label.1", nom)
    Etiquette.Caption = titre
    PlacerControle Etiquette, gauche, haut, largeur, hauteur
End Function

Private Function Bouton(ByVal nom As String, ByVal titre As String, ByVal gauche As Single, _
                         ByVal haut As Single, ByVal largeur As Single) As MSForms.CommandButton
    Set Bouton = Me.Controls.Add("Forms.CommandButton.1", nom)
    Bouton.Caption = titre
    PlacerControle Bouton, gauche, haut, largeur, 25
End Function

Private Function CorrespondAuFiltre(ByVal choix As String, ByVal camion As String) As Boolean
    Select Case choix
        Case FILTRE_TOUS
            CorrespondAuFiltre = True
        Case FILTRE_QUAI
            CorrespondAuFiltre = (Len(camion) = 0)
        Case Else
            CorrespondAuFiltre = (StrComp(choix, camion, vbBinaryCompare) = 0)
    End Select
End Function

Private Sub AjouterPalette(ByRef valeurs As Variant, ByVal code As String, ByVal camion As String)
    Dim indice As Long

    If Len(camion) = 0 Then camion = FILTRE_QUAI
    lstPalettes.AddItem code
    indice = lstPalettes.ListCount - 1
    lstPalettes.List(indice, 1) = camion
    lstPalettes.List(indice, 2) = TexteCellule(valeurs(1, 3))
    lstPalettes.List(indice, 3) = TexteCellule(valeurs(1, 4))
    lstPalettes.List(indice, 4) = TexteCellule(valeurs(1, 5))
    lstPalettes.List(indice, 5) = TexteCellule(valeurs(1, 6))
    Select Case TexteCellule(valeurs(1, 7))
        Case "0": lstPalettes.List(indice, 6) = "Non"
        Case "1": lstPalettes.List(indice, 6) = "Oui"
        Case Else: lstPalettes.List(indice, 6) = "À vérifier"
    End Select
End Sub

Private Sub Rafraichir()
    Dim feuille As Worksheet
    Dim tournees As Worksheet
    Dim valeurs As Variant
    Dim ligne As Long
    Dim dernier As Long
    Dim choix As String
    Dim filtre As String
    Dim code As String
    Dim camion As String
    Dim quantite As Long
    Dim chargees As Long
    Dim anomalies As Long
    Dim poids As Double
    Dim volume As Double

    On Error GoTo Echec
    Set feuille = ThisWorkbook.Worksheets("Palettes")
    Set tournees = ThisWorkbook.Worksheets("Tournees")
    choix = CStr(cboFiltre.Value)
    filtre = Trim$(CStr(txtRecherche.Value))
    lstPalettes.Clear
    cmdModifier.Enabled = False
    dernier = DerniereLignePalettes(feuille)

    ' Le bilan porte sur la tournée entière. La recherche ne filtre que la liste.
    For ligne = PREMIERE_PALETTE To dernier
        If Application.CountA(feuille.Cells(ligne, 2).Resize(1, 7)) > 0 Then
            valeurs = LirePalette(feuille, ligne)
            code = TexteCellule(valeurs(1, 1))
            camion = TexteCellule(valeurs(1, 2))
            If CorrespondAuFiltre(choix, camion) Then
                quantite = quantite + 1
                If Len(ErreurPalette(valeurs, tournees)) = 0 Then
                    poids = poids + CDbl(valeurs(1, 3))
                    volume = volume + CDbl(valeurs(1, 4))
                    chargees = chargees + CLng(valeurs(1, 7))
                Else
                    anomalies = anomalies + 1
                End If
                If Len(filtre) = 0 Or InStr(1, code, filtre, vbTextCompare) > 0 Then
                    AjouterPalette valeurs, code, camion
                End If
            End If
        End If
    Next ligne

    lblBilan.Caption = quantite & " palette(s)  |  " & chargees & " chargée(s)  |  " & _
                       CStr(poids) & " kg  |  " & CStr(volume) & " m3"
    lblMessage.Caption = lstPalettes.ListCount & " résultat(s)."
    If anomalies > 0 Then
        lblMessage.Caption = lblMessage.Caption & " " & anomalies & " ligne(s) invalide(s) exclue(s) des sommes."
    End If
    Exit Sub

Echec:
    lblBilan.Caption = "Bilan indisponible."
    lblMessage.Caption = Err.Description
End Sub

Private Sub cboFiltre_Change()
    If Not mChargement Then Rafraichir
End Sub

Private Sub txtRecherche_Change()
    If Not mChargement Then Rafraichir
End Sub

Private Sub lstPalettes_Change()
    If mChargement Then Exit Sub
    cmdModifier.Enabled = (lstPalettes.ListIndex >= 0)
End Sub

Private Sub lstPalettes_DblClick(ByVal Cancel As MSForms.ReturnBoolean)
    cmdModifier_Click
End Sub

Private Sub cmdModifier_Click()
    If lstPalettes.ListIndex < 0 Then Exit Sub
    PaletteChoisie = CStr(lstPalettes.List(lstPalettes.ListIndex, 0))
    If Not IdentifiantValide(PaletteChoisie) Then
        PaletteChoisie = vbNullString
        lblMessage.Caption = "Corrigez l'identifiant de cette palette dans la feuille Palettes."
        Exit Sub
    End If
    Me.Hide
End Sub

Private Sub cmdExporter_Click()
    ExporterLOADFLOW
End Sub

Private Sub cmdRetour_Click()
    Me.Hide
End Sub

Private Sub UserForm_QueryClose(Cancel As Integer, CloseMode As Integer)
    If CloseMode = vbFormControlMenu Then
        Cancel = True
        cmdRetour_Click
    End If
End Sub
