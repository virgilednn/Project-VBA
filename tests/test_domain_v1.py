"""Cas limites V1 du contrat, des départs et de la publication."""

import io
import json
import unittest
from contextlib import redirect_stderr
from dataclasses import replace
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from loadflow.__main__ import generate, main
from loadflow.domain import (
    Trip,
    action,
    priority,
    read_rows,
    remaining,
    summary,
)
from loadflow.validation import validate_config

ROOT = Path(__file__).resolve().parents[1]
HEADER = "id;truck;kg;m3;rank;stop;loaded\n"


class DomainV1Tests(unittest.TestCase):
    def setUp(self):
        """Charge une copie indépendante du jeu de démonstration."""
        with (ROOT / "config.json").open(encoding="utf-8") as file:
            self.cfg = json.load(file)
        self.rows = read_rows(ROOT / self.cfg["paths"]["input"], self.cfg)

    def test_header_and_row_errors(self):
        """Situe les champs absents, colonnes et valeurs invalides."""
        cases = {
            "": "ligne 1.*en-tête absent",
            HEADER.replace("loaded", "extra"): "ligne 1.*loaded",
            HEADER[:-1] + ";stop\n": "ligne 1.*colonnes en double",
            HEADER + "P;TR-104;1;2;1;1\n": "ligne 2.*colonnes",
            HEADER + "P;TR-104;1;2;1;1;0;9\n": "ligne 2.*colonnes",
            HEADER + "P;TR-104;A;2;1;1;0\n": "ligne 2.*kg",
            HEADER + "P;TR-104;1;2;0;1;0\n": "ligne 2.*rank",
            HEADER + "P;TR-104;1;2;1;0;0\n": "ligne 2.*stop",
            HEADER + "P;;1;2;;1;1\n": "ligne 2.*sans camion",
            HEADER + 'P;TR-104;"1;2;1;1;0\n': "ligne 2.*CSV invalide",
            HEADER + "P;;1;2;;1;0\n P ;;1;2;;1;0\n": "ligne 3.*double",
            HEADER + "P;;1;2;;1;0\np;;1;2;;1;0\n": "ligne 3.*double",
        }
        with TemporaryDirectory() as folder:
            path = Path(folder) / "test.csv"
            for content, message in cases.items():
                with self.subTest(message=message):
                    path.write_text(content, encoding="utf-8-sig")
                    with self.assertRaisesRegex(ValueError, message):
                        read_rows(path, self.cfg)

    def test_empty_snapshot(self):
        """Admet un en-tête seul et conserve les camions vides."""
        self.cfg["expected_pallets"] = {}
        with TemporaryDirectory() as folder:
            path = Path(folder) / "empty.csv"
            path.write_text(HEADER, encoding="utf-8")
            rows = read_rows(path, self.cfg)
        trips = [
            Trip.evaluate(code, rows, self.cfg) for code in self.cfg["trips"]
        ]
        self.assertEqual(
            summary(trips, self.cfg),
            dict(average="0 %", issues=0, ready=0, soon=2),
        )

    def test_departure_boundaries(self):
        """Inclut les deux bornes et conserve la journée de simulation."""
        trip = self.cfg["trips"]["TR-104"]
        for clock, departure, expected in (
            ("14:00", "13:59", False),
            ("14:00", "14:00", True),
            ("14:00", "14:45", True),
            ("14:00", "14:46", False),
            ("23:59", "00:00", False),
        ):
            with self.subTest(clock=clock, departure=departure):
                self.cfg["clock"] = clock
                trip[2] = departure
                actual = Trip.evaluate("TR-104", [], self.cfg)
                self.assertEqual(actual.soon, expected)

    def test_sequence_and_ranks(self):
        """Accepte les arrêts égaux, 3, 2, 2, 1 et les rangs invalides."""
        sample = next(row for row in self.rows if row.truck == "TR-104")
        for reverse, ranks, stops, expected in (
            (True, (1, 2, 3), (3, 3, 1), []),
            (False, (1, 2, 3), (1, 3, 3), []),
            (True, (1, 2, 3), (1, 2, 1), ["order"]),
            (False, (1, 2, 3), (1, 2, 1), ["order"]),
            (True, (1, 1, 3), (3, 3, 1), ["order"]),
            (True, (1, 3, 4), (3, 3, 1), ["order"]),
            (True, (1, 2, 3, 4), (3, 2, 2, 1), []),
            (False, (1, 2, 3), (3, 2, 1), ["order"]),
            (True, (1, 2, 3), (1, 2, 3), ["order"]),
        ):
            with self.subTest(reverse=reverse, ranks=ranks, stops=stops):
                self.cfg["reverse_delivery"] = reverse
                rows = [
                    replace(sample, rank=rank, stop=stop)
                    for rank, stop in zip(ranks, stops, strict=True)
                ]
                trip = Trip.evaluate("TR-104", reversed(rows), self.cfg)
                self.assertEqual(trip.issues, expected)

    def test_configured_priority_and_actions(self):
        """Départage deux anomalies et lit la priorité depuis le JSON."""
        trip = Trip.evaluate("TR-105", self.rows, self.cfg)
        self.assertEqual(priority(trip, self.cfg), 1)
        self.assertEqual(action(trip, self.cfg), self.cfg["actions"]["heavy"])
        self.assertEqual(
            remaining(trip, self.cfg), (Decimal("-120"), Decimal("2.6"))
        )
        trip.issues.insert(0, "order")
        self.assertEqual(action(trip, self.cfg), self.cfg["actions"]["heavy"])
        levels = self.cfg["priority_order"]
        levels[0], levels[1] = levels[1], levels[0]
        self.assertEqual(action(trip, self.cfg), self.cfg["actions"]["order"])

    def test_demo_correction(self):
        """Rejoue la limite de Dijon avec un seuil inchangé."""
        self.cfg["types"]["Fourgon"]["kg"] = "3500"
        trip = Trip.evaluate("TR-105", self.rows, self.cfg)
        self.assertEqual(trip.issues, [])
        self.assertEqual(
            remaining(trip, self.cfg), (Decimal(380), Decimal("2.6"))
        )
        self.assertEqual(action(trip, self.cfg), self.cfg["actions"]["ok"])
        self.assertEqual(
            priority(trip, self.cfg), len(self.cfg["priority_order"])
        )

    def test_missing_pallets_from_departure(self):
        """Vérifie les palettes présentes, en retard et au mauvais quai."""
        self.cfg["expected_pallets"] = {
            "TR-109": ["pl-063", "PL-064", "PL-080", "PL-099"],
        }
        trip = Trip.evaluate("TR-109", self.rows, self.cfg)
        self.assertEqual(trip.missing, ())
        self.cfg["clock"] = "16:20"
        trip = Trip.evaluate("TR-109", self.rows, self.cfg)
        self.assertEqual(
            trip.missing, ("pl-063", "PL-064", "PL-080", "PL-099")
        )
        self.assertEqual(trip.issues, ["absent"])
        self.assertEqual(priority(trip, self.cfg), 1)

    def test_expected_pallets_cleared_when_loaded(self):
        """Alerte à l'heure du départ puis disparition après chargement."""
        self.cfg["expected_pallets"] = {"TR-109": ["PL-063", "PL-064"]}
        self.cfg["clock"] = "16:20"
        trip = Trip.evaluate("TR-109", self.rows, self.cfg)
        self.assertEqual(trip.missing, ("PL-063", "PL-064"))
        self.assertEqual(trip.issues, ["absent"])
        loaded = [
            replace(row, loaded=True) if row.code == "PL-063" else row
            for row in self.rows
        ]
        trip = Trip.evaluate("TR-109", loaded, self.cfg)
        self.assertEqual(trip.missing, ("PL-064",))
        self.assertEqual(trip.issues, ["absent"])
        loaded = [
            replace(row, loaded=True) if row.code == "PL-064" else row
            for row in loaded
        ]
        trip = Trip.evaluate("TR-109", loaded, self.cfg)
        self.assertEqual((trip.missing, trip.issues), ((), []))

    def test_csv_measure_and_truck_errors(self):
        """Refuse colonne absente, camion inconnu et mesures invalides."""
        cases = {
            HEADER.replace("kg;", ""): "ligne 1.*kg",
            HEADER + "P;TR-999;1;2;1;1;0\n": "ligne 2.*camion inconnu",
            HEADER + "P;TR-104;0;2;1;1;0\n": "ligne 2.*kg",
            HEADER + "P;TR-104;1;-0,5;1;1;0\n": "ligne 2.*m3",
            HEADER + "P;TR-104;1;NaN;1;1;0\n": "ligne 2.*m3",
            HEADER + "P;;1;2;0;1;1\n": "ligne 2.*sans camion",
            HEADER + "P;TR-104;1;2;1;1;2\n": "ligne 2.*loaded",
        }
        with TemporaryDirectory() as folder:
            path = Path(folder) / "test.csv"
            for content, message in cases.items():
                with self.subTest(message=message):
                    path.write_text(content, encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, message):
                        read_rows(path, self.cfg)

    def test_invalid_trip_settings(self):
        """Refuse une heure de tournée invalide et un manifeste inconnu."""
        cfg = json.loads(json.dumps(self.cfg))
        cfg["trips"]["TR-104"][2] = "14:60"
        with self.assertRaisesRegex(ValueError, "TR-104.*14:60"):
            validate_config(cfg, "input")
        cfg = json.loads(json.dumps(self.cfg))
        cfg["expected_pallets"] = {"TR-999": ["PL-001"]}
        with self.assertRaisesRegex(ValueError, "inconnue"):
            validate_config(cfg, "input")

    def test_invalid_configuration(self):
        """Refuse les valeurs incompatibles avant toute génération."""
        for key, value in (
            ("clock", "24:00"),
            ("window_min", True),
            ("warning", "1,01"),
            ("types", {"Porteur": {"kg": 0, "m3": 16}}),
            ("priority_order", [["heavy"], ["ok"]]),
            ("actions", {"heavy": "missing_action"}),
            ("expected_pallets", {"TR-104": ["P", "p"]}),
        ):
            with self.subTest(key=key):
                with self.assertRaises(ValueError):
                    validate_config({**self.cfg, key: value}, "input")

    def test_portable_output_names(self):
        """Vérifie les noms réservés sur les postes Windows."""
        invalid = ("aux.html", "views\\flow.html", "C:flow.html", "flow.txt")
        for name in invalid:
            self.cfg["paths"]["flow"] = name
            with self.subTest(name=name):
                with self.assertRaisesRegex(ValueError, "noms HTML portables"):
                    validate_config(self.cfg, "input")

    def test_generation_failure_keeps_previous_pages(self):
        """Restaure le lot précédent si la seconde installation échoue."""
        original_replace = Path.replace

        def fail_second(path, dest):
            """Laisse la première installation passer, puis simule un refus."""
            if path.name == "flow":
                raise OSError("écriture interrompue")
            return original_replace(path, dest)

        with TemporaryDirectory() as folder:
            self.cfg["paths"]["output"] = folder
            keys = ("dashboard", "flow")
            destinations = [Path(folder) / self.cfg["paths"][k] for k in keys]
            for key, path in zip(keys, destinations, strict=True):
                path.write_text(key, encoding="utf-8")
            with patch.object(Path, "replace", fail_second):
                with self.assertRaisesRegex(OSError, "interrompue"):
                    generate(ROOT, self.cfg)
            self.assertEqual(
                [path.read_text(encoding="utf-8") for path in destinations],
                list(keys),
            )
            self.assertEqual(set(Path(folder).iterdir()), set(destinations))

    def test_cli_invalid_json(self):
        """Affiche le contexte de l’erreur sans traceback utilisateur."""
        with TemporaryDirectory() as folder:
            config = Path(folder) / "broken.json"
            config.write_text('{"trips": }', encoding="utf-8")
            stderr = io.StringIO()
            with redirect_stderr(stderr):
                self.assertEqual(main([str(config)]), 1)
            self.assertIn("broken.json", stderr.getvalue())
            self.assertIn("line 1", stderr.getvalue())

    def test_cli_rejects_non_object_config(self):
        """Refuse un JSON valide sans objet de configuration."""
        with TemporaryDirectory() as folder:
            config = Path(folder) / "list.json"
            config.write_text('["trips"]', encoding="utf-8")
            stderr = io.StringIO()
            with redirect_stderr(stderr):
                self.assertEqual(main([str(config)]), 1)
            self.assertIn("objet JSON", stderr.getvalue())

    def test_ordinary_failure_keeps_previous_pages(self):
        """Conserve la paire HTML quand la source suivante est invalide."""
        with TemporaryDirectory() as folder:
            output = Path(folder) / "out"
            output.mkdir()
            self.cfg["paths"]["output"] = str(output)
            keys = ("dashboard", "flow")
            pages = [output / self.cfg["paths"][k] for k in keys]
            for key, page in zip(keys, pages, strict=True):
                page.write_text(key, encoding="utf-8")
            bad = Path(folder) / "bad.csv"
            bad.write_text(HEADER + "P;TR-999;1;2;1;1;0\n", encoding="utf-8")
            self.cfg["paths"]["input"] = str(bad)
            with self.assertRaisesRegex(ValueError, "camion inconnu"):
                generate(ROOT, self.cfg)
            self.assertEqual(
                [page.read_text(encoding="utf-8") for page in pages],
                list(keys),
            )
            self.assertEqual(set(output.iterdir()), set(pages))

    def test_open_uses_configured_destination(self):
        """Ouvre le tableau configuré et gère une demande non honorée."""
        with patch("loadflow.__main__.generate") as generate_pages:
            path = ROOT / "web output" / "résumé.html"
            generate_pages.return_value = path
            with patch("loadflow.__main__.webbrowser.open") as open_page:
                open_page.side_effect = [True, False]
                args = [str(ROOT / "config.json"), "--open"]
                self.assertEqual(main(args), 0)
                open_page.assert_called_once_with(path.as_uri())
                with redirect_stderr(io.StringIO()):
                    self.assertEqual(main(args), 1)
