"""Contrôles du contrat, des calculs et des deux sorties."""

import ast
import json
import re
import unittest
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from loadflow.__main__ import generate
from loadflow.domain import Trip, positive, read_rows, stage, summary

ROOT = Path(__file__).resolve().parents[1]


class ProjectTests(unittest.TestCase):
    def setUp(self):
        """Recharge chaque scénario sans modifier le jeu de référence."""
        with (ROOT / "config.json").open(encoding="utf-8") as file:
            self.cfg = json.load(file)
        self.csv = ROOT / self.cfg["paths"]["input"]
        self.rows = read_rows(self.csv, self.cfg)
        self.trips = [
            Trip.evaluate(k, self.rows, self.cfg) for k in self.cfg["trips"]
        ]

    def test_demo(self):
        """Compare à des calculs manuels sur les dix départs."""
        self.assertEqual(len(self.rows), 82)
        weights = "2250 7060 1970 7500 3120 5400 7280 2220 6480 2330".split()
        volumes = "7.8 26.4 6.9 25.7 13.4 19.5 23.9 16.8 23.4 8.8".split()
        self.assertEqual([t.kg for t in self.trips], [int(x) for x in weights])
        self.assertEqual(
            [t.m3 for t in self.trips], [Decimal(x) for x in volumes]
        )
        self.assertEqual(
            summary(self.trips, self.cfg),
            dict(average="81,8 %", issues=6, ready=17, soon=2),
        )
        issues = "|absent||near|heavy|order|near|large||".split("|")
        expected = [item.split(",") if item else [] for item in issues]
        self.assertEqual([t.issues for t in self.trips], expected)

    def test_limits(self):
        """Vérifie égalité, surcharge simultanée et seuil réglable."""
        limits = self.cfg["types"]["Porteur"]
        for kg, m3, issues in [
            (7500, 25.7, ["near"]),
            (7499, 25, ["heavy", "large"]),
        ]:
            limits.update(kg=kg, m3=m3)
            t = Trip.evaluate("TR-104", self.rows, self.cfg)
            self.assertEqual(t.issues, issues)
        self.cfg["warning"] = 0.75
        t = Trip.evaluate("TR-101", self.rows, self.cfg)
        self.assertEqual(t.issues, ["near"])

    def test_capacity_boundaries(self):
        """Distingue égalité exacte, dépassement isolé et seuil inclus."""
        limits = self.cfg["types"]["Porteur"]
        for kg, m3, issues in (
            (7500, 32, ["near"]),
            (8000, 25.7, ["near"]),
            (7499.99, 32, ["heavy"]),
            (7500, 25.69, ["large"]),
            (7499.99, 25.69, ["heavy", "large"]),
        ):
            limits.update(kg=kg, m3=m3)
            t = Trip.evaluate("TR-104", self.rows, self.cfg)
            self.assertEqual(t.issues, issues)
        limits.update(kg=8000, m3=32)
        for warning, issues in (("0,93", ["near"]), ("0,94", [])):
            self.cfg["warning"] = warning
            t = Trip.evaluate("TR-104", self.rows, self.cfg)
            self.assertEqual(t.issues, issues)
        limits.update(kg=10000, m3=27.4)
        for warning, issues in (("0,9379", ["near"]), ("0,938", [])):
            self.cfg["warning"] = warning
            t = Trip.evaluate("TR-104", self.rows, self.cfg)
            self.assertEqual(t.issues, issues)

    def test_summary_counts_alert_once(self):
        """Compte une alerte par camion et exclut les tournées en vigilance."""
        self.cfg["types"]["Fourgon"].update(kg=3000, m3=10)
        trips = [
            Trip.evaluate(k, self.rows, self.cfg) for k in self.cfg["trips"]
        ]
        dijon = next(t for t in trips if t.code == "TR-105")
        self.assertEqual(dijon.issues, ["heavy", "large"])
        self.assertEqual(
            summary(trips, self.cfg),
            dict(average="81,8 %", issues=6, ready=17, soon=2),
        )
        self.cfg["types"]["Fourgon"].update(kg=3000, m3=16)
        self.cfg["warning"] = "0,8"
        trips = [
            Trip.evaluate(k, self.rows, self.cfg) for k in self.cfg["trips"]
        ]
        self.assertEqual(
            summary(trips, self.cfg),
            dict(average="81,8 %", issues=7, ready=5, soon=2),
        )

    def test_flow(self):
        """Vérifie les quatre états et la priorité de l'alerte."""
        groups = [
            stage(p, next((t for t in self.trips if t.code == p.truck), None))
            for p in self.rows
        ]
        self.assertEqual(
            [
                groups.count(k)
                for k in ("waiting", "assigned", "loading", "alert")
            ],
            [3, 17, 9, 53],
        )

    def test_input(self):
        """Contrôle les mesures et empêche le double comptage."""
        self.assertEqual(positive("1,2"), Decimal("1.2"))
        for x in ("NaN", "-2", "0", "Infinity"):
            self.assertRaises(ValueError, positive, x)
        with TemporaryDirectory() as folder:
            path = Path(folder) / "test.csv"
            original = self.csv.read_text(encoding="utf-8")
            for change in ("PL-001", "PL-002"):
                data = original.replace("PL-002", change)
                if change == "PL-002":
                    data = data.replace("TR-104", "X")
                path.write_text(data, encoding="utf-8")
                self.assertRaises(ValueError, read_rows, path, self.cfg)

    def test_pages(self):
        """Vérifie navigation, données, absence de dépendances distantes."""
        with TemporaryDirectory() as folder:
            paths = self.cfg["paths"]
            paths["output"] = folder
            generate(ROOT, self.cfg)
            for key in ("flow", "dashboard"):
                html = (Path(folder) / paths[key]).read_text(encoding="utf-8")
                for target in ("flow", "dashboard"):
                    self.assertIn(f'href="{paths[target]}"', html)
                self.assertIn(paths["input"], html)
                self.assertIn("81,8 %", html)
                self.assertNotIn("https://", html)
                self.assertNotIn("$boxes", html)
            self.assertEqual(html.count("<article data-trip="), 10)

    def test_control_order(self):
        """Classe les contrôles par priorité puis heure de départ."""
        with TemporaryDirectory() as folder:
            self.cfg["paths"]["output"] = folder
            generate(ROOT, self.cfg)
            page = Path(folder) / self.cfg["paths"]["dashboard"]
            html = page.read_text(encoding="utf-8")
        order = re.findall(r'data-trip-target="(\d+)"', html)
        self.assertEqual(
            order, ["1", "4", "7", "5", "3", "6", "0", "2", "8", "9"]
        )

    def test_more_than_twelve_pallets(self):
        """Génère treize palettes sur un camion sans perdre aucun ID."""
        lines = ["id;truck;kg;m3;rank;stop;loaded\n"]
        for rank in range(1, 14):
            stop = max(1, 4 - (rank - 1) // 4)
            code = f"PL-{100 + rank}"
            lines.append(f"{code};TR-104;100;1;{rank};{stop};0\n")
        with TemporaryDirectory() as folder:
            source = Path(folder) / "many.csv"
            source.write_text("".join(lines), encoding="utf-8")
            self.cfg["paths"]["input"] = str(source)
            self.cfg["paths"]["output"] = folder
            generate(ROOT, self.cfg)
            dashboard = Path(folder) / self.cfg["paths"]["dashboard"]
            flow = Path(folder) / self.cfg["paths"]["flow"]
            dashboard = dashboard.read_text(encoding="utf-8")
            flow = flow.read_text(encoding="utf-8")
        for rank in range(1, 14):
            code = f"PL-{100 + rank}"
            self.assertIn(code, dashboard)
            self.assertIn(code, flow)
        self.assertIn('data-palette-detail="12"', dashboard)
        self.assertEqual(
            flow.count('<article class="card" data-flow-card'), 13
        )

    def test_limit_change_regenerates_views(self):
        """Relaie la génération après passage de Fourgon à 3 500 kg."""
        self.cfg["types"]["Fourgon"]["kg"] = 3500
        with TemporaryDirectory() as folder:
            self.cfg["paths"]["output"] = folder
            generate(ROOT, self.cfg)
            for key in ("dashboard", "flow"):
                path = Path(folder) / self.cfg["paths"][key]
                html = path.read_text("utf-8")
                if key == "dashboard":
                    self.assertIn("89,1 %", html)
                self.assertIn("Séquence incorrecte", html)
                self.assertNotIn(
                    '<span class="badge bad">Surcharge</span>', html
                )

    def test_export_regenerates_both_views(self):
        """Vérifie une surcharge puis sa disparition après correction."""
        source = self.csv.read_text(encoding="utf-8")
        with TemporaryDirectory() as folder:
            path = Path(folder) / "export.csv"
            paths = self.cfg["paths"]
            paths.update(input=str(path), output=folder, flow="flux #1.html")
            for weight, overloaded in ((610, True), (420, False)):
                edited = source.replace(
                    "PL-035;TR-105;610;", f"PL-035;TR-105;{weight};"
                )
                path.write_bytes(edited.replace("\n", "\r\n").encode("ascii"))
                generate(ROOT, self.cfg)
                for key in ("flow", "dashboard"):
                    html = (Path(folder) / paths[key]).read_text("utf-8")
                    badge = '<span class="badge bad">Surcharge</span>'
                    self.assertEqual(badge in html, overloaded)
                    self.assertIn('href="flux%20%231.html"', html)
                    self.assertIn("export.csv", html)

    def test_style(self):
        """Contrôle la limite de lignes et les commentaires Python."""
        for folder in ("loadflow", "tests"):
            for path in (ROOT / folder).glob("*.py"):
                tree = ast.parse(path.read_text(encoding="utf-8"))
                for node in ast.walk(tree):
                    if isinstance(node, ast.FunctionDef):
                        self.assertTrue(ast.get_docstring(node), node.name)
                        self.assertLessEqual(
                            node.end_lineno - node.lineno + 1, 25, node.name
                        )
