Option Explicit

Public Const PREMIERE_PALETTE As Long = 6
Public Const PREMIERE_TOURNEE As Long = 6

Private Const ERR_LOADFLOW As Long = vbObjectError + 2400

Public Function DerniereLignePalettes(ByVal feuille As Worksheet) As Long
    Dim colonne As Long
    Dim ligne As Long

    DerniereLignePalettes = PREMIERE_PALETTE - 1
    For colonne = 2 To 8
        ligne = feuille.Cells(feuille.Rows.Count, colonne).End(xlUp).Row
        If ligne > DerniereLignePalettes Then DerniereLignePalettes = ligne
    Next colonne
End Function

Public Function LirePalette(ByVal feuille As Worksheet, ByVal ligne As Long) As Variant
    LirePalette = feuille.Cells(ligne, 2).Resize(1, 7).Value2
End Function

Public Function LignePalette(ByVal code As String, ByVal feuille As Worksheet) As Long
    Dim ligne As Long
    Dim dernier As Long
    Dim contenu As Variant

    dernier = DerniereLignePalettes(feuille)
    For ligne = PREMIERE_PALETTE To dernier
        contenu = feuille.Cells(ligne, 2).Value2
        If Not IsError(contenu) Then
            If StrComp(CStr(contenu), code, vbTextCompare) = 0 Then
                LignePalette = ligne
                Exit Function
            End If
        End If
    Next ligne
End Function

Public Function IdentifiantValide(ByVal valeur As String) As Boolean
    Const LETTRES_CHIFFRES As String = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
    Const CARACTERES_ADMIS As String = LETTRES_CHIFFRES & "-_"
    Dim position As Long

    If Len(valeur) = 0 Then Exit Function
    If InStr(1, LETTRES_CHIFFRES, Left$(valeur, 1), vbBinaryCompare) = 0 Then Exit Function
    For position = 2 To Len(valeur)
        If InStr(1, CARACTERES_ADMIS, Mid$(valeur, position, 1), vbBinaryCompare) = 0 Then Exit Function
    Next position
    IdentifiantValide = True
End Function

Public Function EstMesureValide(ByVal valeur As Double) As Boolean
    EstMesureValide = valeur > 0
End Function

Public Function LireMesure(ByVal texte As String, ByRef valeur As Double) As Boolean
    Dim position As Long
    Dim caractere As String
    Dim separateurVu As Boolean
    Dim chiffreVu As Boolean
    Dim parties() As String
    Dim exposant As String

    ' Accepte les deux séparateurs décimaux et la notation scientifique affichée par Excel.
    texte = UCase$(Trim$(texte))
    If Len(texte) = 0 Then Exit Function
    parties = Split(texte, "E")
    If UBound(parties) > 1 Then Exit Function
    If UBound(parties) = 1 Then
        exposant = parties(1)
        If Left$(exposant, 1) = "+" Or Left$(exposant, 1) = "-" Then exposant = Mid$(exposant, 2)
        If Not ChiffresDecimaux(exposant) Then Exit Function
    End If

    For position = 1 To Len(parties(0))
        caractere = Mid$(parties(0), position, 1)
        Select Case caractere
            Case "0" To "9"
                chiffreVu = True
            Case ",", "."
                If separateurVu Then Exit Function
                separateurVu = True
            Case Else
                Exit Function
        End Select
    Next position
    If Not chiffreVu Then Exit Function

    On Error GoTo MesureInvalide
    valeur = Val(Replace(texte, ",", "."))
    LireMesure = EstMesureValide(valeur)
MesureInvalide:
End Function

Private Function ChiffresDecimaux(ByVal texte As String) As Boolean
    Dim position As Long
    Dim caractere As String

    If Len(texte) = 0 Then Exit Function
    For position = 1 To Len(texte)
        caractere = Mid$(texte, position, 1)
        If caractere < "0" Or caractere > "9" Then Exit Function
    Next position
    ChiffresDecimaux = True
End Function

Public Function LireEntier(ByVal texte As String, ByRef valeur As Long) As Boolean
    texte = Trim$(texte)
    If Not ChiffresDecimaux(texte) Then Exit Function

    On Error GoTo EntierInvalide
    valeur = CLng(texte)
    LireEntier = valeur > 0
EntierInvalide:
End Function

Private Function ValeurNumerique(ByVal valeur As Variant) As Boolean
    Select Case VarType(valeur)
        Case vbByte, vbInteger, vbLong, vbSingle, vbDouble, vbCurrency, vbDecimal
            ValeurNumerique = True
    End Select
End Function

Private Function CelluleEntiere(ByVal valeur As Variant, ByVal minimum As Long, _
                                ByVal maximum As Long) As Boolean
    If Not ValeurNumerique(valeur) Then Exit Function
    If CDbl(valeur) < minimum Or CDbl(valeur) > maximum Then Exit Function
    CelluleEntiere = CDbl(valeur) = Fix(CDbl(valeur))
End Function

Public Function DerniereLigneTournees(ByVal feuille As Worksheet) As Long
    DerniereLigneTournees = feuille.Cells(feuille.Rows.Count, 2).End(xlUp).Row
End Function

Public Function LigneTournee(ByVal code As String, ByVal feuille As Worksheet, _
                             Optional ByVal comparaison As VbCompareMethod = vbBinaryCompare) As Long
    Dim ligne As Long
    Dim reference As Variant

    For ligne = PREMIERE_TOURNEE To DerniereLigneTournees(feuille)
        reference = feuille.Cells(ligne, 2).Value2
        If Not IsError(reference) Then
            If StrComp(CStr(reference), code, comparaison) = 0 Then
                LigneTournee = ligne
                Exit Function
            End If
        End If
    Next ligne
End Function

Public Function ErreurPalette(ByRef valeurs As Variant, ByVal tournees As Worksheet) As String
    Dim colonne As Long
    Dim camion As String

    For colonne = 1 To 7
        If IsError(valeurs(1, colonne)) Then
            ErreurPalette = "Une cellule contient une erreur Excel."
            Exit Function
        End If
    Next colonne
    If VarType(valeurs(1, 1)) <> vbString Or Not IdentifiantValide(CStr(valeurs(1, 1))) Then
        ErreurPalette = "Saisissez un identifiant texte en lettres ASCII, chiffres, tirets ou soulignés."
    ElseIf Not ValeurNumerique(valeurs(1, 3)) Then
        ErreurPalette = "Le poids (kg) doit être un nombre positif."
    ElseIf Not EstMesureValide(CDbl(valeurs(1, 3))) Then
        ErreurPalette = "Le poids (kg) doit être strictement positif."
    ElseIf Not ValeurNumerique(valeurs(1, 4)) Then
        ErreurPalette = "Le volume (m3) doit être un nombre positif."
    ElseIf Not EstMesureValide(CDbl(valeurs(1, 4))) Then
        ErreurPalette = "Le volume (m3) doit être strictement positif."
    ElseIf Not CelluleEntiere(valeurs(1, 6), 1, 2147483647) Then
        ErreurPalette = "L'arrêt de livraison doit être un entier positif."
    ElseIf Not CelluleEntiere(valeurs(1, 7), 0, 1) Then
        ErreurPalette = "Le chargement doit valoir 0 ou 1."
    Else
        camion = CStr(valeurs(1, 2))
        If Len(camion) = 0 Then
            If Len(CStr(valeurs(1, 5))) > 0 Or CLng(valeurs(1, 7)) = 1 Then
                ErreurPalette = "Une palette à quai doit avoir un rang vide et rester non chargée."
            End If
        ElseIf Not IdentifiantValide(camion) Or LigneTournee(camion, tournees) = 0 Then
            ErreurPalette = "Choisissez une tournée connue."
        ElseIf Not CelluleEntiere(valeurs(1, 5), 1, 2147483647) Then
            ErreurPalette = "Le rang de pose doit être un entier positif."
        End If
    End If
End Function

Public Sub EcrirePalette(ByVal feuille As Worksheet, ByVal tournees As Worksheet, _
                        ByVal codeOriginal As String, ByRef valeurs As Variant)
    Dim ligne As Long
    Dim code As String
    Dim diagnostic As String
    Dim cible As Range

    diagnostic = ErreurPalette(valeurs, tournees)
    If Len(diagnostic) > 0 Then Err.Raise ERR_LOADFLOW, "LOADFLOW", diagnostic
    code = CStr(valeurs(1, 1))
    ligne = LignePalette(code, feuille)

    If Len(codeOriginal) = 0 Then
        If ligne > 0 Then
            Err.Raise ERR_LOADFLOW, "LOADFLOW", "Cet identifiant existe déjà. Recherchez la palette pour la modifier."
        End If
        ligne = DerniereLignePalettes(feuille) + 1
    Else
        If StrComp(code, codeOriginal, vbBinaryCompare) <> 0 Or ligne = 0 Then
            Err.Raise ERR_LOADFLOW, "LOADFLOW", "La palette sélectionnée a changé. Recherchez-la à nouveau."
        End If
        If StrComp(CStr(feuille.Cells(ligne, 2).Value2), codeOriginal, vbBinaryCompare) <> 0 Then
            Err.Raise ERR_LOADFLOW, "LOADFLOW", "L'identifiant de la palette a changé. Recherchez-la à nouveau."
        End If
    End If

    ' Écrit une seule ligne en une opération après vérification des sept champs.
    Set cible = feuille.Cells(ligne, 2).Resize(1, 7)
    cible.Cells(1, 1).Resize(1, 2).NumberFormat = "@"
    cible.Value2 = valeurs
End Sub

Public Function TexteCellule(ByVal valeur As Variant) As String
    If IsError(valeur) Then
        TexteCellule = "#ERREUR"
    Else
        TexteCellule = CStr(valeur)
    End If
End Function

Private Function NombreCSV(ByVal nombre As Double) As String
    ' Str$ utilise le point quelle que soit la configuration des décimales d'Excel.
    NombreCSV = Trim$(Str$(nombre))
    If Left$(NombreCSV, 1) = "." Then NombreCSV = "0" & NombreCSV
End Function

Public Function CheminCSV(ByVal classeur As Workbook, ByVal nom As String) As String
    Dim dossier As String
    Dim separateur As String

    dossier = classeur.Path
    If Len(dossier) = 0 Or InStr(dossier, "://") > 0 Then
        Err.Raise ERR_LOADFLOW, "LOADFLOW", "Enregistrez d'abord le classeur dans un dossier local."
    End If
    If Len(nom) < 5 Then
        Err.Raise ERR_LOADFLOW, "LOADFLOW", "Parametres!C6 doit contenir un nom simple terminé par .csv."
    End If
    If LCase$(Right$(nom, 4)) <> ".csv" Or Not IdentifiantValide(Left$(nom, Len(nom) - 4)) Then
        Err.Raise ERR_LOADFLOW, "LOADFLOW", "Parametres!C6 doit contenir un nom simple terminé par .csv."
    End If

    separateur = Application.PathSeparator
    If Left$(dossier, 1) = "/" Then separateur = "/"
    If Right$(dossier, 1) <> separateur Then dossier = dossier & separateur
    CheminCSV = dossier & nom
End Function

Private Function TexteCSV(ByVal feuille As Worksheet, ByVal tournees As Worksheet, _
                          ByVal separateur As String) As String
    Dim ligne As Long
    Dim dernier As Long
    Dim valeurs As Variant
    Dim diagnostic As String
    Dim rang As String
    Dim texte As String
    Dim lignes() As String
    Dim nombre As Long
    Dim plage As Range

    If separateur <> ";" Then
        Err.Raise ERR_LOADFLOW, "LOADFLOW", "Parametres!C7 doit contenir un point-virgule."
    End If
    dernier = DerniereLignePalettes(feuille)
    ReDim lignes(0 To dernier - PREMIERE_PALETTE + 1)
    lignes(0) = "id;truck;kg;m3;rank;stop;loaded"
    For ligne = PREMIERE_PALETTE To dernier
        Set plage = feuille.Cells(ligne, 2).Resize(1, 7)
        If Application.CountA(plage) > 0 Then
            valeurs = plage.Value2
            diagnostic = ErreurPalette(valeurs, tournees)
            If Len(diagnostic) > 0 Then
                Err.Raise ERR_LOADFLOW, "LOADFLOW", "Palettes, ligne " & ligne & ". " & diagnostic
            End If
            If LignePalette(CStr(valeurs(1, 1)), feuille) <> ligne Then
                Err.Raise ERR_LOADFLOW, "LOADFLOW", "Identifiant en double à la ligne " & ligne & "."
            End If

            rang = vbNullString
            If Len(CStr(valeurs(1, 2))) > 0 Then rang = CStr(CLng(valeurs(1, 5)))
            texte = Join(Array(CStr(valeurs(1, 1)), CStr(valeurs(1, 2)), _
                               NombreCSV(CDbl(valeurs(1, 3))), NombreCSV(CDbl(valeurs(1, 4))), _
                               rang, CStr(CLng(valeurs(1, 6))), CStr(CLng(valeurs(1, 7)))), separateur)
            nombre = nombre + 1
            lignes(nombre) = texte
        End If
    Next ligne
    ReDim Preserve lignes(0 To nombre)
    TexteCSV = Join(lignes, vbCrLf) & vbCrLf
End Function

Private Function CheminExiste(ByVal chemin As String) As Boolean
    Dim attributs As Long

    On Error GoTo Introuvable
    attributs = GetAttr(chemin)
    CheminExiste = True
    Exit Function

Introuvable:
    If Err.Number <> 53 And Err.Number <> 76 Then
        Err.Raise Err.Number, Err.Source, Err.Description
    End If
End Function

Private Function CheminAuxiliaire(ByVal chemin As String, ByVal extension As String) As String
    Dim indice As Long
    Dim candidat As String

    For indice = 1 To 999
        candidat = chemin & ".loadflow-" & indice & extension
        If Not CheminExiste(candidat) Then
            CheminAuxiliaire = candidat
            Exit Function
        End If
    Next indice
    Err.Raise ERR_LOADFLOW, "LOADFLOW", "Aucun nom de fichier temporaire n'est disponible."
End Function

Private Sub EcrireOctetsASCII(ByVal chemin As String, ByVal texte As String)
    Dim octets() As Byte
    Dim position As Long
    Dim canal As Integer
    Dim ouvert As Boolean
    Dim diagnostic As String

    ReDim octets(0 To Len(texte) - 1)
    For position = 1 To Len(texte)
        octets(position - 1) = CByte(Asc(Mid$(texte, position, 1)))
    Next position

    On Error GoTo Echec
    canal = FreeFile
    Open chemin For Binary Access Write Lock Read Write As #canal
    ouvert = True
    Put #canal, , octets
    Close #canal
    Exit Sub

Echec:
    diagnostic = Err.Description
    On Error Resume Next
    If ouvert Then Close #canal
    On Error GoTo 0
    Err.Raise ERR_LOADFLOW, "LOADFLOW", diagnostic
End Sub

#If Mac Then
Private Sub EcrireCSVAutorise(ByVal chemin As String, ByVal contenu As String, _
                             ByVal existe As Boolean)
    Dim classeur As Workbook
    Dim feuille As Worksheet
    Dim lignes() As String
    Dim valeurs() As Variant
    Dim indice As Long
    Dim fichiers As Variant
    Dim alertes As Boolean
    Dim affichage As Boolean
    Dim diagnostic As String

    alertes = Application.DisplayAlerts
    affichage = Application.ScreenUpdating
    On Error GoTo Echec
    If existe Then
        fichiers = Array(chemin)
        If Not GrantAccessToMultipleFiles(fichiers) Then
            Err.Raise ERR_LOADFLOW, "LOADFLOW", "Excel n'a pas reçu l'autorisation pour le CSV."
        End If
    End If

    ' Le moteur Enregistrer sous d'Excel sait ouvrir les chemins Unicode.
    ' Une seule colonne de texte conserve les lignes CSV déjà validées.
    lignes = Split(contenu, vbCrLf)
    ReDim valeurs(1 To UBound(lignes), 1 To 1)
    For indice = 1 To UBound(lignes)
        valeurs(indice, 1) = lignes(indice - 1)
    Next indice

    Application.ScreenUpdating = False
    Set classeur = Application.Workbooks.Add(xlWBATWorksheet)
    Set feuille = classeur.Worksheets(1)
    With feuille.Range("A1").Resize(UBound(valeurs, 1), 1)
        .NumberFormat = "@"
        .Value2 = valeurs
    End With
    Application.DisplayAlerts = False
    classeur.SaveAs Filename:=chemin, FileFormat:=xlTextWindows, Local:=False
    classeur.Close SaveChanges:=False
    Application.DisplayAlerts = alertes
    Application.ScreenUpdating = affichage
    Exit Sub

Echec:
    diagnostic = Err.Description
    On Error Resume Next
    If Not classeur Is Nothing Then classeur.Close SaveChanges:=False
    Application.DisplayAlerts = alertes
    Application.ScreenUpdating = affichage
    On Error GoTo 0
    Err.Raise ERR_LOADFLOW, "LOADFLOW", "Écriture du CSV impossible : " & diagnostic & vbCrLf & chemin
End Sub
#End If

Public Sub ExporterCSV(ByVal feuille As Worksheet, ByVal tournees As Worksheet, _
                       ByVal chemin As String, ByVal separateur As String)
    Dim contenu As String
    Dim existe As Boolean
#If Not Mac Then
    Dim temporaire As String
    Dim sauvegarde As String
    Dim ancienDeplace As Boolean
#End If
    Dim diagnostic As String

    On Error GoTo Echec
    contenu = TexteCSV(feuille, tournees, separateur)
    existe = CheminExiste(chemin)
    If existe Then
        If (GetAttr(chemin) And vbDirectory) <> 0 Then
            Err.Raise ERR_LOADFLOW, "LOADFLOW", "Un dossier porte déjà le nom du CSV demandé."
        End If
        If MsgBox("Remplacer le CSV existant ?" & vbCrLf & chemin, _
                  vbYesNo Or vbDefaultButton2 Or vbQuestion, "Export LOADFLOW") <> vbYes Then Exit Sub
    End If
#If Mac Then
    EcrireCSVAutorise chemin, contenu, existe
    diagnostic = "CSV exporté." & vbCrLf & chemin
#Else
    If existe Then sauvegarde = CheminAuxiliaire(chemin, ".bak")
    temporaire = CheminAuxiliaire(chemin, ".tmp")
    EcrireOctetsASCII temporaire, contenu

    ' Le fichier précédent est conservé jusqu'à la pose du nouvel instantané.
    If Len(sauvegarde) > 0 Then
        Name chemin As sauvegarde
        ancienDeplace = True
    End If
    Name temporaire As chemin
    temporaire = vbNullString
    ancienDeplace = False

    If Len(sauvegarde) > 0 Then
        On Error Resume Next
        Kill sauvegarde
        If Err.Number = 0 Then sauvegarde = vbNullString
        On Error GoTo 0
    End If
    diagnostic = "CSV exporté." & vbCrLf & chemin
    If Len(sauvegarde) > 0 Then diagnostic = diagnostic & vbCrLf & "Copie précédente : " & sauvegarde
#End If
    MsgBox diagnostic, vbInformation, "Export LOADFLOW"
    Exit Sub

Echec:
    diagnostic = Err.Description
#If Not Mac Then
    On Error Resume Next
    If ancienDeplace Then
        Err.Clear
        Name sauvegarde As chemin
        If Err.Number <> 0 Then
            diagnostic = diagnostic & vbCrLf & "Le CSV précédent est disponible ici :" & vbCrLf & sauvegarde
        End If
    End If
    If Len(temporaire) > 0 Then Kill temporaire
    On Error GoTo 0
#End If
    Err.Raise ERR_LOADFLOW, "LOADFLOW", diagnostic
End Sub
