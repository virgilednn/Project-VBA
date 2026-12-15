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
        """Compare à des calculs manuels sur les quatre départs."""
        self.assertEqual(len(self.rows), 17)
        self.assertEqual([t.kg for t in self.trips], [6400, 3090, 2800, 1740])
        self.assertEqual([t.m3 for t in self.trips], [24, 12, 9, 8])
        self.assertEqual(
            summary(self.trips, self.cfg),
            dict(average="69 %", issues=2, ready=4, soon=2),
        )
        self.assertEqual(
            [t.issues for t in self.trips], [[], ["heavy"], ["order"], []]
        )

    def test_limits(self):
        """Vérifie égalité, surcharge simultanée et seuil réglable."""
        limits = self.cfg["types"]["Porteur"]
        for kg, m3, issues in [
            (6400, 24, ["near"]),
            (6399, 23, ["heavy", "large"]),
        ]:
            limits.update(kg=kg, m3=m3)
            t = Trip.evaluate("TR-104", self.rows, self.cfg)
            self.assertEqual(t.issues, issues)
        self.cfg["warning"] = 0.58
        t = Trip.evaluate("TR-412", self.rows, self.cfg)
        self.assertEqual(t.issues, ["near"])

    def test_capacity_boundaries(self):
        """Distingue égalité exacte, dépassement isolé et seuil inclus."""
        limits = self.cfg["types"]["Porteur"]
        for kg, m3, issues in (
            (6400, 32, ["near"]),
            (8000, 24, ["near"]),
            (6399.99, 24, ["heavy"]),
            (6400, 23.99, ["large"]),
            (6399.99, 23.99, ["heavy", "large"]),
        ):
            limits.update(kg=kg, m3=m3)
            t = Trip.evaluate("TR-104", self.rows, self.cfg)
            self.assertEqual(t.issues, issues)
        limits.update(kg=8000, m3=32)
        for warning, issues in (("0,8", ["near"]), ("0,81", [])):
            self.cfg["warning"] = warning
            t = Trip.evaluate("TR-104", self.rows, self.cfg)
            self.assertEqual(t.issues, issues)
        limits.update(kg=10000, m3=25)
        for warning, issues in (("0,96", ["near"]), ("0,97", [])):
            self.cfg["warning"] = warning
            t = Trip.evaluate("TR-104", self.rows, self.cfg)
            self.assertEqual(t.issues, issues)

    def test_summary_counts_alert_once(self):
        """Compte une alerte par camion et exclut les tournées en vigilance."""
        self.cfg["types"]["Fourgon"].update(kg=3000, m3=10)
        trips = [
            Trip.evaluate(k, self.rows, self.cfg) for k in self.cfg["trips"]
        ]
        dijon = next(t for t in trips if t.code == "TR-208")
        self.assertEqual(dijon.issues, ["heavy", "large"])
        self.assertEqual(
            summary(trips, self.cfg),
            dict(average="69 %", issues=2, ready=4, soon=2),
        )
        self.cfg["types"]["Fourgon"].update(kg=3000, m3=16)
        self.cfg["warning"] = "0,79"
        trips = [
            Trip.evaluate(k, self.rows, self.cfg) for k in self.cfg["trips"]
        ]
        self.assertEqual(
            summary(trips, self.cfg),
            dict(average="69 %", issues=3, ready=2, soon=2),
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
            [1, 4, 6, 6],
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
                self.assertIn("69 %", html)
                self.assertNotIn("https://", html)
                self.assertNotIn("$boxes", html)
            self.assertEqual(html.count("<article data-trip="), 4)

    def test_control_order(self):
        """Classe les contrôles par priorité puis heure de départ."""
        with TemporaryDirectory() as folder:
            self.cfg["paths"]["output"] = folder
            generate(ROOT, self.cfg)
            page = Path(folder) / self.cfg["paths"]["dashboard"]
            html = page.read_text(encoding="utf-8")
        order = re.findall(r'data-trip-target="(\d+)"', html)
        self.assertEqual(order, ["1", "2", "0", "3"])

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
                    self.assertIn("88,3 %", html)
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
            for weight, overloaded in ((980, True), (800, False)):
                edited = source.replace(
                    "PL-011;TR-208;980;", f"PL-011;TR-208;{weight};"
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
