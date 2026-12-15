Option Explicit

Public VersControle As Boolean

Private WithEvents txtRecherche As MSForms.TextBox
Private WithEvents txtCode As MSForms.TextBox
Private WithEvents cboTournee As MSForms.ComboBox
Private WithEvents txtPoids As MSForms.TextBox
Private WithEvents txtVolume As MSForms.TextBox
Private WithEvents txtRang As MSForms.TextBox
Private WithEvents txtArret As MSForms.TextBox
Private WithEvents chkChargee As MSForms.CheckBox
Private WithEvents cmdRechercher As MSForms.CommandButton
Private WithEvents cmdNouveau As MSForms.CommandButton
Private WithEvents cmdEnregistrer As MSForms.CommandButton
Private WithEvents cmdControle As MSForms.CommandButton
Private WithEvents cmdFermer As MSForms.CommandButton

Private lblMode As MSForms.Label
Private lblTournee As MSForms.Label
Private lblMessage As MSForms.Label
Private mCodeOriginal As String
Private mModification As Boolean
Private mChargement As Boolean

Private Sub UserForm_Initialize()
    Me.Caption = "LOADFLOW | Affectation des palettes"
    Me.Width = 478
    Me.Height = 347

    Set lblMode = Etiquette("lblMode", "Nouvelle palette", 16, 12, 420, 20)
    lblMode.Font.Bold = True
    lblMode.Font.Size = 12

    Set txtRecherche = Champ("txtRecherche", "Rechercher par ID", 16, 51, 170)
    Set cmdRechercher = Bouton("cmdRechercher", "Rechercher", 194, 49, 95)
    Set cmdNouveau = Bouton("cmdNouveau", "Nouvelle palette", 298, 49, 145)

    Set txtCode = Champ("txtCode", "Identifiant", 16, 96, 171)
    Set cboTournee = Me.Controls.Add("Forms.ComboBox.1", "cboTournee")
    PlacerControle cboTournee, 194, 96, 249, 21
    Etiquette "lblCamion", "Tournée", 194, 81, 249, 14
    cboTournee.Style = fmStyleDropDownList

    Set lblTournee = Etiquette("lblTournee", vbNullString, 194, 122, 249, 28)
    lblTournee.WordWrap = True

    Set txtPoids = Champ("txtPoids", "Poids (kg)", 16, 168, 101)
    Set txtVolume = Champ("txtVolume", "Volume (m3)", 125, 168, 101)
    Set txtRang = Champ("txtRang", "Rang de pose", 234, 168, 101)
    Set txtArret = Champ("txtArret", "Arrêt de livraison", 343, 168, 100)

    Set chkChargee = Me.Controls.Add("Forms.CheckBox.1", "chkChargee")
    chkChargee.Caption = "Palette chargée"
    PlacerControle chkChargee, 16, 200, 130, 20

    Set lblMessage = Etiquette("lblMessage", vbNullString, 16, 229, 427, 37)
    lblMessage.WordWrap = True

    Set cmdEnregistrer = Bouton("cmdEnregistrer", "Enregistrer la palette", 16, 274, 140)
    Set cmdControle = Bouton("cmdControle", "Contrôler et exporter", 165, 274, 145)
    Set cmdFermer = Bouton("cmdFermer", "Fermer", 319, 274, 124)
    cmdFermer.Cancel = True

    mChargement = True
    ChargerTournees ThisWorkbook.Worksheets("Tournees"), cboTournee, False
    InitialiserSaisie
End Sub

Private Function Etiquette(ByVal nom As String, ByVal titre As String, ByVal gauche As Single, _
                           ByVal haut As Single, ByVal largeur As Single, _
                           ByVal hauteur As Single) As MSForms.Label
    Set Etiquette = Me.Controls.Add("Forms.Label.1", nom)
    Etiquette.Caption = titre
    PlacerControle Etiquette, gauche, haut, largeur, hauteur
End Function

Private Function Champ(ByVal nom As String, ByVal titre As String, ByVal gauche As Single, _
                        ByVal haut As Single, ByVal largeur As Single) As MSForms.TextBox
    Etiquette "lbl" & nom, titre, gauche, haut - 15, largeur, 14
    Set Champ = Me.Controls.Add("Forms.TextBox.1", nom)
    PlacerControle Champ, gauche, haut, largeur, 21
    Champ.ControlTipText = titre
End Function

Private Function Bouton(ByVal nom As String, ByVal titre As String, ByVal gauche As Single, _
                         ByVal haut As Single, ByVal largeur As Single) As MSForms.CommandButton
    Set Bouton = Me.Controls.Add("Forms.CommandButton.1", nom)
    Bouton.Caption = titre
    PlacerControle Bouton, gauche, haut, largeur, 24
End Function

Private Sub Message(ByVal texte As String, ByVal erreur As Boolean)
    lblMessage.Caption = texte
    If erreur Then
        lblMessage.ForeColor = RGB(156, 37, 46)
    Else
        lblMessage.ForeColor = RGB(32, 63, 81)
    End If
End Sub

Private Sub InfoTournee()
    Dim feuille As Worksheet
    Dim ligne As Long

    If cboTournee.ListIndex < 0 Then
        lblTournee.Caption = "Choisissez une tournée valide ou À quai."
    ElseIf cboTournee.ListIndex = 0 Then
        lblTournee.Caption = "À quai, laissez le rang vide et la case décochée."
    Else
        Set feuille = ThisWorkbook.Worksheets("Tournees")
        ligne = LigneTournee(CStr(cboTournee.Value), feuille)
        If ligne > 0 Then
            lblTournee.Caption = feuille.Cells(ligne, 4).Text & "  |  " & _
                                 feuille.Cells(ligne, 5).Text & "  |  " & feuille.Cells(ligne, 6).Text
        End If
    End If
End Sub

Private Sub InitialiserSaisie()
    mChargement = True
    mCodeOriginal = vbNullString
    txtCode.Locked = False
    txtCode.Value = vbNullString
    txtRecherche.Value = vbNullString
    cboTournee.ListIndex = 0
    txtPoids.Value = vbNullString
    txtVolume.Value = vbNullString
    txtRang.Value = vbNullString
    txtArret.Value = vbNullString
    chkChargee.Value = False
    mModification = False
    mChargement = False
    lblMode.Caption = "Nouvelle palette"
    InfoTournee
    Message "Saisissez un nouvel identifiant ou recherchez une palette existante.", False
End Sub

Private Function ConfirmerAbandon() As Boolean
    ConfirmerAbandon = True
    If mModification Then
        ConfirmerAbandon = (MsgBox("Abandonner la saisie en cours ?", _
            vbQuestion Or vbYesNo Or vbDefaultButton2, "LOADFLOW") = vbYes)
    End If
End Function

Public Sub ChoisirPalette(ByVal code As String)
    Dim ligne As Long
    Dim indice As Long
    Dim valeurs As Variant
    Dim feuille As Worksheet
    Dim diagnostic As String

    On Error GoTo Echec
    Set feuille = ThisWorkbook.Worksheets("Palettes")
    code = Trim$(code)
    If Len(code) = 0 Then
        Message "Saisissez l'identifiant de la palette à rechercher.", True
        Exit Sub
    End If

    ligne = LignePalette(code, feuille)
    If ligne = 0 Then
        Message "Palette introuvable. Vérifiez l'identifiant ou choisissez Nouvelle palette.", True
        Exit Sub
    End If
    If Not ConfirmerAbandon() Then Exit Sub

    valeurs = LirePalette(feuille, ligne)
    mChargement = True
    mCodeOriginal = CStr(valeurs(1, 1))
    txtCode.Value = mCodeOriginal
    txtCode.Locked = True
    txtRecherche.Value = mCodeOriginal
    cboTournee.ListIndex = -1
    If Len(TexteCellule(valeurs(1, 2))) = 0 Then
        cboTournee.ListIndex = 0
    Else
        For indice = 1 To cboTournee.ListCount - 1
            If StrComp(CStr(cboTournee.List(indice)), TexteCellule(valeurs(1, 2)), vbBinaryCompare) = 0 Then
                cboTournee.ListIndex = indice
                Exit For
            End If
        Next indice
    End If
    txtPoids.Value = TexteCellule(valeurs(1, 3))
    txtVolume.Value = TexteCellule(valeurs(1, 4))
    txtRang.Value = TexteCellule(valeurs(1, 5))
    txtArret.Value = TexteCellule(valeurs(1, 6))
    chkChargee.Value = (TexteCellule(valeurs(1, 7)) = "1")

    mModification = False
    mChargement = False
    lblMode.Caption = "Modifier " & mCodeOriginal
    InfoTournee
    diagnostic = ErreurPalette(valeurs, ThisWorkbook.Worksheets("Tournees"))
    If Len(diagnostic) > 0 Then
        Message diagnostic, True
    Else
        Message "Palette retrouvée.", False
    End If
    Exit Sub

Echec:
    mChargement = False
    Message Err.Description, True
End Sub

Private Sub RefuserSaisie(ByVal texte As String, ByVal controle As MSForms.Control)
    Message texte, True
    controle.SetFocus
End Sub

Private Function ValeursSaisies(ByRef valeurs As Variant) As Boolean
    Dim code As String
    Dim camion As String
    Dim kg As Double
    Dim m3 As Double
    Dim rang As Long
    Dim arret As Long
    Dim chargee As Long

    code = Trim$(CStr(txtCode.Value))
    If Not IdentifiantValide(code) Then
        RefuserSaisie "Saisissez un identifiant commençant par une lettre ASCII ou un chiffre.", txtCode
        Exit Function
    End If
    If cboTournee.ListIndex < 0 Then
        RefuserSaisie "Choisissez une tournée ou À quai.", cboTournee
        Exit Function
    End If
    If cboTournee.ListIndex > 0 Then camion = CStr(cboTournee.Value)
    If Not LireMesure(CStr(txtPoids.Value), kg) Then
        RefuserSaisie "Le poids (kg) doit être un nombre strictement positif.", txtPoids
        Exit Function
    End If
    If Not LireMesure(CStr(txtVolume.Value), m3) Then
        RefuserSaisie "Le volume (m3) doit être un nombre strictement positif.", txtVolume
        Exit Function
    End If
    If Not LireEntier(CStr(txtArret.Value), arret) Then
        RefuserSaisie "L'arrêt de livraison doit être un entier positif.", txtArret
        Exit Function
    End If
    If Len(camion) > 0 Then
        If Not LireEntier(CStr(txtRang.Value), rang) Then
            RefuserSaisie "Le rang de pose doit être un entier positif.", txtRang
            Exit Function
        End If
    Else
        If Len(Trim$(CStr(txtRang.Value))) > 0 Then
            RefuserSaisie "Laissez le rang vide pour une palette à quai.", txtRang
            Exit Function
        End If
        If chkChargee.Value Then
            RefuserSaisie "Attribuez une tournée avant de marquer la palette chargée.", chkChargee
            Exit Function
        End If
    End If

    If chkChargee.Value Then chargee = 1
    ReDim valeurs(1 To 1, 1 To 7)
    valeurs(1, 1) = code
    If Len(camion) > 0 Then
        valeurs(1, 2) = camion
        valeurs(1, 5) = rang
    End If
    valeurs(1, 3) = kg
    valeurs(1, 4) = m3
    valeurs(1, 6) = arret
    valeurs(1, 7) = chargee
    ValeursSaisies = True
End Function

Private Sub SaisieModifiee()
    If mChargement Then Exit Sub
    mModification = True
    Message "Saisie en cours.", False
End Sub

Private Sub txtCode_Change()
    SaisieModifiee
End Sub

Private Sub cboTournee_Change()
    If mChargement Then Exit Sub
    InfoTournee
    SaisieModifiee
End Sub

Private Sub txtPoids_Change()
    SaisieModifiee
End Sub

Private Sub txtVolume_Change()
    SaisieModifiee
End Sub

Private Sub txtRang_Change()
    SaisieModifiee
End Sub

Private Sub txtArret_Change()
    SaisieModifiee
End Sub

Private Sub chkChargee_Click()
    SaisieModifiee
End Sub

Private Sub cmdRechercher_Click()
    ChoisirPalette CStr(txtRecherche.Value)
End Sub

Private Sub txtRecherche_KeyDown(ByVal KeyCode As MSForms.ReturnInteger, ByVal Shift As Integer)
    If KeyCode = vbKeyReturn Then
        KeyCode = 0
        cmdRechercher_Click
    End If
End Sub

Private Sub cmdNouveau_Click()
    If Not ConfirmerAbandon() Then Exit Sub
    InitialiserSaisie
    txtCode.SetFocus
End Sub

Private Sub cmdEnregistrer_Click()
    Dim valeurs As Variant
    Dim code As String

    On Error GoTo Echec
    If Not ValeursSaisies(valeurs) Then Exit Sub
    EcrirePalette ThisWorkbook.Worksheets("Palettes"), ThisWorkbook.Worksheets("Tournees"), mCodeOriginal, valeurs

    code = CStr(valeurs(1, 1))
    mModification = False
    ChoisirPalette code
    Message "Palette enregistrée dans la feuille. Enregistrez le classeur pour conserver la modification.", False
    Exit Sub

Echec:
    Message Err.Description, True
End Sub

Private Sub cmdControle_Click()
    If mModification Then
        Message "La saisie en cours reste ouverte. Le contrôle porte sur les lignes enregistrées.", False
    End If
    VersControle = True
    Me.Hide
End Sub

Private Sub cmdFermer_Click()
    If ConfirmerAbandon() Then Me.Hide
End Sub

Private Sub UserForm_QueryClose(Cancel As Integer, CloseMode As Integer)
    If CloseMode = vbFormControlMenu Then
        Cancel = True
        cmdFermer_Click
    End If
End Sub
