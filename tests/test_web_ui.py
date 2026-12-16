"""Contrôles de l'interface web : KPI, vues 3D, registre et thème."""

import json
import re
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from loadflow.__main__ import generate
from loadflow.domain import (
    Trip,
    overview,
    read_rows,
    stage_counts,
    truck_counts,
)
from loadflow.validation import validate_config

ROOT = Path(__file__).resolve().parents[1]

NEW_LABELS = (
    "theme_dark",
    "theme_light",
    "view_3d",
    "view_table",
    "view_3d_hint",
    "zoom",
    "reset_view",
    "overview_title",
    "overview_hint",
    "total_palettes",
    "total_trucks",
    "loaded_pallets",
    "to_load_pallets",
    "unassigned_pallets",
    "departed_trucks",
    "charts_title",
    "charts_hint",
    "stage_chart",
    "truck_chart",
    "builder_title",
    "builder_hint",
    "builder_object",
    "builder_dimension",
    "builder_measure",
    "builder_chart",
    "builder_filter",
    "builder_name",
    "builder_add",
    "builder_reset",
    "registry_title",
    "registry_hint",
)

NEW_PATHS = (
    "scene_style",
    "charts_style",
    "scene_script",
    "charts_script",
    "theme_script",
)


def count(pattern, text):
    """Compte les occurrences d’un motif dans un texte donné."""
    return len(re.findall(pattern, text))


class WebUITests(unittest.TestCase):
    def setUp(self):
        """Recharge la configuration et le lot témoin sans les altérer."""
        with (ROOT / "config.json").open(encoding="utf-8") as file:
            self.cfg = json.load(file)
        self.rows = read_rows(ROOT / self.cfg["paths"]["input"], self.cfg)
        self.trips = [
            Trip.evaluate(code, self.rows, self.cfg)
            for code in self.cfg["trips"]
        ]

    def generate_pages(self, folder):
        """Génère dashboard et flux dans un dossier temporaire isolé."""
        self.cfg["paths"]["output"] = folder
        generate(ROOT, self.cfg)
        paths = self.cfg["paths"]
        dashboard = (Path(folder) / paths["dashboard"]).read_text("utf-8")
        flow = (Path(folder) / paths["flow"]).read_text("utf-8")
        return dashboard, flow

    def test_overview_counts(self):
        """Vérifie les KPI de flotte à 14:00 puis à 15:30."""
        data = overview(self.rows, self.trips, self.cfg)
        self.assertEqual(data["palettes"], 82)
        self.assertEqual(data["trucks"], 10)
        self.assertEqual(data["loaded"], 44)
        self.assertEqual(data["to_load"], 38)
        self.assertEqual(data["unassigned"], 3)
        self.assertEqual(data["departed"], 4)
        late = {**self.cfg, "clock": "15:30"}
        self.assertEqual(overview(self.rows, self.trips, late)["departed"], 7)

    def test_stage_and_truck_counts(self):
        """Compare la répartition par étape et par camion au témoin."""
        self.assertEqual(
            stage_counts(self.rows, self.trips),
            {"waiting": 3, "assigned": 17, "loading": 9, "alert": 53},
        )
        counts = truck_counts(self.rows, self.trips)
        self.assertIn(("", 3), counts)
        self.assertIn(("TR-104", 11), counts)
        self.assertIn(("TR-109", 12), counts)

    def test_theme_in_generated_pages(self):
        """Le thème clair par défaut et son bouton sont présents partout."""
        with TemporaryDirectory() as folder:
            dashboard, flow = self.generate_pages(folder)
        for html in (dashboard, flow):
            self.assertIn('data-theme="light"', html)
            self.assertIn("data-theme-toggle", html)
            self.assertIn('[data-theme="dark"]', html)
            self.assertNotRegex(html, r"https?://")
            self.assertNotRegex(html, r"\$[a-z_]+")
        cards = '<article class="card" data-flow-card'
        self.assertEqual(flow.count(cards), 82)

    def test_dashboard_3d_default_view(self):
        """Les quatre camions affichent la scène 3D avec 12 emplacements."""
        with TemporaryDirectory() as folder:
            dashboard, _ = self.generate_pages(folder)
        pressed = r'<button type="button" data-view="3d" aria-pressed="true"'
        self.assertEqual(count(pressed, dashboard), 10)
        panels = (
            (r'<div data-view-panel="3d" id="view3d-\d+">', 10),
            (r'<div data-view-panel="iso" id="iso-\d+" hidden>', 10),
            (r'<div data-view-panel="plan" id="plan-\d+" hidden>', 10),
            (r'class="pallet3d ', 79),
            (r'class="slot3d"', 41),
        )
        for pattern, expected in panels:
            self.assertEqual(count(pattern, dashboard), expected, pattern)
        self.assertIn("data-table-palette=", dashboard)

    def test_trip_zero_scene_counts(self):
        """Le premier camion parti expose cinq palettes chargées."""
        with TemporaryDirectory() as folder:
            dashboard, _ = self.generate_pages(folder)
        match = re.search(
            r'<article data-trip="0"[^>]*>([\s\S]*?)</article>', dashboard
        )
        self.assertIsNotNone(match)
        body = match.group(1)
        self.assertIn('id="view3d-0"', body)
        self.assertEqual(count(r'class="pallet3d loaded"', body), 5)
        self.assertEqual(count(r'class="pallet3d planned"', body), 0)

    def test_registry_and_chart_payload(self):
        """Le registre compte 82 lignes et le JSON 82 palettes, 10 camions."""
        with TemporaryDirectory() as folder:
            dashboard, _ = self.generate_pages(folder)
        registry = re.search(
            r'<table class="data-table registry-table">[\s\S]*?'
            r"<tbody>([\s\S]*?)</tbody>",
            dashboard,
        )
        self.assertIsNotNone(registry)
        self.assertEqual(count(r"<tr>", registry.group(1)), 82)
        data = re.search(
            r'<script type="application/json" id="chart-data">'
            r"([\s\S]*?)</script>",
            dashboard,
        )
        self.assertIsNotNone(data)
        payload = json.loads(data.group(1))
        self.assertEqual(len(payload["palettes"]), 82)
        self.assertEqual(len(payload["camions"]), 10)

    def test_chart_builder_controls(self):
        """La section du constructeur et ses contrôles sont rendus."""
        with TemporaryDirectory() as folder:
            dashboard, _ = self.generate_pages(folder)
        markers = (
            'id="chart-builder"',
            "data-chart-builder",
            "data-builder-object",
            "data-builder-dimension",
            "data-builder-measure",
            "data-builder-type",
            "data-builder-filter",
            "data-builder-title",
            "data-builder-add",
            "data-builder-reset",
            "data-builder-preview",
            "data-gallery-grid",
        )
        for marker in markers:
            self.assertIn(marker, dashboard, marker)

    def many_palettes(self, folder):
        """Écrit treize palettes sur TR-101 puis génère les pages."""
        lines = ["id;truck;kg;m3;rank;stop;loaded\n"]
        for rank in range(1, 14):
            stop = max(1, 4 - (rank - 1) // 4)
            lines.append(f"PL-{100 + rank};TR-101;100;1;{rank};{stop};0\n")
        source = Path(folder) / "many.csv"
        source.write_text("".join(lines), encoding="utf-8")
        self.cfg["paths"]["input"] = str(source)
        return self.generate_pages(folder)

    def test_more_than_twelve_pallets_views(self):
        """Un camion de 13 palettes passe au plan et au tableau sans 3D."""
        with TemporaryDirectory() as folder:
            dashboard, _ = self.many_palettes(folder)
        panel = re.search(
            r'<article data-trip="0"[^>]*>([\s\S]*?)</article>', dashboard
        )
        self.assertIsNotNone(panel)
        body = panel.group(1)
        self.assertIn("<code>TR-101</code>", body)
        self.assertIn('data-view="plan"', body)
        self.assertIn('data-view="table"', body)
        self.assertNotIn('data-view="3d"', body)
        self.assertNotIn('data-view="iso"', body)
        self.assertNotIn("view3d-", body)
        table = re.search(
            r'<table class="data-table palette-table">[\s\S]*?</table>', body
        )
        self.assertIsNotNone(table)
        markup = table.group(0)
        self.assertEqual(count(r"data-table-palette=", markup), 13)
        for rank in range(1, 14):
            self.assertIn(f"PL-{100 + rank}", markup)

    def test_new_path_required(self):
        """Retirer un nouveau chemin fait échouer validation et génération."""
        for key in NEW_PATHS:
            broken = deepcopy(self.cfg)
            del broken["paths"][key]
            with self.subTest(path=key):
                with self.assertRaises(ValueError):
                    validate_config(broken, "input")
                with TemporaryDirectory() as folder:
                    broken["paths"]["output"] = folder
                    with self.assertRaises(ValueError):
                        generate(ROOT, broken)

    def test_new_labels_defined(self):
        """Les nouveaux libellés du contrat UI sont présents et non vides."""
        labels = self.cfg["labels"]
        for key in NEW_LABELS:
            with self.subTest(label=key):
                self.assertIn(key, labels)
                self.assertIsInstance(labels[key], str)
                self.assertTrue(labels[key].strip())
        for key in NEW_PATHS:
            self.assertIn(key, self.cfg["paths"])
