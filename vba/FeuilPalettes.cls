Option Explicit

' Coller cet événement dans la feuille Palettes, accessible depuis Microsoft Excel Objects.
Private Sub Worksheet_BeforeDoubleClick(ByVal Target As Range, Cancel As Boolean)
    Dim code As Variant

    If Target.CountLarge <> 1 Then Exit Sub
    If Target.Row < PREMIERE_PALETTE Or Target.Column < 2 Or Target.Column > 8 Then Exit Sub

    code = Me.Cells(Target.Row, 2).Value2
    If IsError(code) Then Exit Sub
    If Len(CStr(code)) = 0 Then Exit Sub

    Cancel = True
    If Not IdentifiantValide(CStr(code)) Then
        MsgBox "L'identifiant de cette ligne est invalide.", vbExclamation, "LOADFLOW"
        Exit Sub
    End If
    If LignePalette(CStr(code), Me) <> Target.Row Then
        MsgBox "Cet identifiant figure déjà sur une autre ligne du registre.", vbExclamation, "LOADFLOW"
        Exit Sub
    End If
    OuvrirPaletteLOADFLOW CStr(code)
End Sub
