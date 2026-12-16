"""Contrôle du rapprochement des deux sources et des cas de saisie."""

import json
import unittest
from pathlib import Path
from xml.etree import ElementTree as xml
from zipfile import ZipFile

from loadflow.domain import read_rows
from loadflow.excel import read_excel, records, value

ROOT = Path(__file__).resolve().parents[1]


class ExcelTests(unittest.TestCase):
    def test_equivalence(self):
        """Le jeu livré est identique dans le classeur et le CSV."""
        cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
        path = ROOT / cfg["paths"]["workbook"]
        rows = read_excel(path, cfg)
        self.assertEqual(rows, read_rows(ROOT / cfg["paths"]["input"], cfg))
        self.assertEqual(len(rows), 82)
        with ZipFile(path) as archive:
            self.assertIsNone(archive.testzip())
            project = archive.read("xl/vbaProject.bin")
            names = (
                "frmAffectation",
                "frmControle",
                "modExpedition",
                "modInterface",
                "FeuilPalettes",
            )
            for name in names:
                self.assertIn(name.encode("utf-16le"), project)

    def test_cells(self):
        """Couvre les formats de cellules d'Excel et les rangs vides."""
        sheet = xml.fromstring(
            '<worksheet><sheetData><row r="7"/><row r="8">'
            '<c r="B8" t="inlineStr"><is><t>PL-100</t></is></c>'
            '<c r="D8"><v>400.0</v></c><c r="G8"><v>2.0</v></c>'
            "</row></sheetData></worksheet>"
        )
        line, row = next(records(sheet, []))
        self.assertEqual(
            (line, row["id"], row["truck"], row["stop"]),
            (8, "PL-100", "", "2"),
        )
        for body in ("<f>1</f><v>1</v>", "<f>1</f>"):
            self.assertRaises(
                ValueError, value, xml.fromstring(f"<c>{body}</c>"), []
            )

    def test_excel_float_noise(self):
        """Supprime le bruit binaire des réels enregistrés par Excel."""
        for raw, expected in (
            ("2.2000000000000002", "2.2"),
            ("2.2999999999999998", "2.3"),
            ("420.0", "420"),
        ):
            cell = xml.fromstring(f"<c><v>{raw}</v></c>")
            self.assertEqual(value(cell, []), expected)

    def test_rich_inline_text(self):
        """Conserve les fragments de texte et ignore la phonétique Excel."""
        cell = xml.fromstring(
            '<c t="inlineStr"><is>\n <r><t>PL</t></r><r><t>-1</t></r>\n'
            "<rPh><t>annotation</t></rPh></is></c>"
        )
        self.assertEqual(value(cell, []), "PL-1")

    def test_invalid_shared_string(self):
        """Refuse un index de chaîne partagée non numérique ou absent."""
        for raw in ("x", "99"):
            cell = xml.fromstring(f'<c r="B6" t="s"><v>{raw}</v></c>')
            with self.assertRaises(ValueError):
                value(cell, ["PL-001"])
