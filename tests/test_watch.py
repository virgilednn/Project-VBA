"""Contrôles de la surveillance des sources et du rechargement optionnel."""

import io
import json
import unittest
from contextlib import redirect_stderr
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from loadflow.__main__ import (
    generate,
    main,
    reload_settings,
    watch,
    watched_paths,
)

ROOT = Path(__file__).resolve().parents[1]
ASSETS = (
    "layout",
    "style",
    "logo",
    "school_logo",
    "script",
    "truck",
    "scene_style",
    "charts_style",
    "scene_script",
    "charts_script",
    "theme_script",
)


class WatchTests(unittest.TestCase):
    def setUp(self):
        """Charge la configuration de référence."""
        with (ROOT / "config.json").open(encoding="utf-8") as file:
            self.cfg = json.load(file)

    def test_reload_meta_only_when_requested(self):
        """Ajoute la balise de rechargement uniquement avec reload."""
        with TemporaryDirectory() as folder:
            self.cfg["paths"]["output"] = folder
            generate(ROOT, self.cfg, reload=5)
            pages = [
                (Path(folder) / self.cfg["paths"][key]).read_text("utf-8")
                for key in ("dashboard", "flow")
            ]
            generate(ROOT, self.cfg)
            plain = [
                (Path(folder) / self.cfg["paths"][key]).read_text("utf-8")
                for key in ("dashboard", "flow")
            ]
        tag = '<meta http-equiv="refresh" content="5">'
        for html in pages:
            self.assertIn(tag, html)
            self.assertIn("meta[http-equiv=refresh]", html)
        for html in plain:
            self.assertNotIn(tag, html)

    def test_reload_default_in_watch_mode(self):
        """Recharge au retour au navigateur en veille, sans minuterie."""
        args = SimpleNamespace(watch=True, reload=None)
        self.assertEqual(reload_settings(args), (None, True))
        args.reload = 0
        self.assertEqual(reload_settings(args), (None, False))
        args.reload = 5
        self.assertEqual(reload_settings(args), (5, False))
        args.watch = False
        args.reload = None
        self.assertEqual(reload_settings(args), (None, False))

    def test_live_reload_script(self):
        """Le mode veille recharge la page au retour dans le navigateur."""
        with TemporaryDirectory() as folder:
            self.cfg["paths"]["output"] = folder
            generate(ROOT, self.cfg, live=True)
            html = (Path(folder) / self.cfg["paths"]["dashboard"]).read_text(
                "utf-8"
            )
        self.assertIn("location.reload", html)
        self.assertNotIn('http-equiv="refresh"', html)

    def test_watch_observes_both_sources(self):
        """La veille surveille le CSV et le classeur en même temps."""
        paths = watched_paths(ROOT, self.cfg, ROOT / "config.json")
        names = {path.name for path in paths}
        self.assertIn("expeditions_camions.csv", names)
        self.assertIn("LOADFLOW.xlsm", names)
        self.assertIn("config.json", names)

    def isolated_config(self, root):
        """Prépare une copie isolée du jeu de données dans un dossier."""
        cfg = deepcopy(self.cfg)
        for key in ASSETS:
            cfg["paths"][key] = str((ROOT / cfg["paths"][key]).resolve())
        source = root / "expeditions.csv"
        source.write_text(
            (ROOT / cfg["paths"]["input"]).read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        cfg["paths"]["input"] = str(source)
        cfg["paths"]["output"] = str(root / "out")
        config_path = root / "config.json"
        config_path.write_text(json.dumps(cfg), encoding="utf-8")
        return cfg, source, config_path

    def test_watch_regenerates_after_change(self):
        """Régénère les pages dès que le CSV change puis s’arrête."""
        with TemporaryDirectory() as folder:
            root = Path(folder)
            cfg, source, config_path = self.isolated_config(root)
            generate(root, cfg)
            calls = []

            def fake_sleep(seconds):
                """Simule le cycle de veille et coupe après régénération."""
                calls.append(seconds)
                if len(calls) == 1:
                    body = source.read_text(encoding="utf-8").rstrip()
                    body += "\nPL-999;;500;2.0;;1;0\n"
                    source.write_text(body, encoding="utf-8")
                elif len(calls) == 3:
                    raise KeyboardInterrupt

            with patch("loadflow.__main__.sleep", side_effect=fake_sleep):
                result = watch(config_path, cfg)
            flow = (root / "out" / cfg["paths"]["flow"]).read_text("utf-8")
            self.assertEqual(result, 0)
            self.assertIn("PL-999", flow)
            self.assertEqual(calls[0], 0.5)

    def test_reload_requires_watch(self):
        """Refuse --reload sans --watch et borne l’intervalle."""
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = main([str(ROOT / "config.json"), "--reload", "5"])
            bounded = main(
                [str(ROOT / "config.json"), "--watch", "--reload", "3601"]
            )
        self.assertEqual((code, bounded), (1, 1))
        self.assertIn("--watch", stderr.getvalue())
        self.assertIn("entre 0 et 3600", stderr.getvalue())
