"""Point d'entrée de la génération hors connexion."""

import argparse
import json
import sys
import webbrowser
from datetime import datetime
from pathlib import Path
from shutil import copy2
from tempfile import TemporaryDirectory

from .domain import Trip, read_rows
from .render import Renderer
from .validation import validate_config


def source_rows(base, cfg, excel):
    """Lit le format demandé sans modifier la source ni le CSV."""
    if excel:
        from .excel import read_excel

        return read_excel(base / cfg["paths"]["workbook"], cfg)
    return read_rows(base / cfg["paths"]["input"], cfg)


def build_pages(base, cfg, rows):
    """Rend les deux pages avec un même lot et une même date."""
    trips = [Trip.evaluate(code, rows, cfg) for code in cfg["trips"]]
    trips.sort(key=lambda t: t.time)
    renderer = Renderer(base, cfg, trips, rows)
    stamp = datetime.now().astimezone().strftime("%d/%m/%Y · %H:%M %z")
    return {
        "dashboard": renderer.page("dashboard", renderer.dashboard(), stamp),
        "flow": renderer.page("flow", renderer.flow(rows), stamp),
    }


def stage_pages(staging, output, pages, paths):
    """Prépare chaque page et copie la version précédente si elle existe."""
    files = []
    for key, content in pages.items():
        dest = output / paths[key]
        if dest.is_symlink() or (dest.exists() and not dest.is_file()):
            raise ValueError(f"{dest} doit désigner un fichier ordinaire")
        draft = staging / key
        draft.write_text(content, encoding="utf-8")
        backup = None
        if dest.exists():
            backup = staging / f"{key}.backup"
            copy2(dest, backup)
        files.append((draft, dest, backup))
    return files


def replace_pages(files):
    """Installe les pages préparées et restaure le lot après un échec."""
    installed = []
    try:
        for draft, dest, backup in files:
            draft.replace(dest)
            installed.append((dest, backup))
    except OSError:
        for dest, backup in reversed(installed):
            if backup is None:
                dest.unlink()
            else:
                backup.replace(dest)
        raise


def validate_destinations(base, source_key, output, paths):
    """Empêche la génération d’écraser une source ou un modèle."""
    assets = (
        source_key,
        "layout",
        "style",
        "logo",
        "script",
        "truck",
        "scene_style",
        "charts_style",
        "scene_script",
        "charts_script",
        "theme_script",
    )
    protected = {(base / paths[key]).resolve() for key in assets}
    for key in ("dashboard", "flow"):
        if (output / paths[key]).resolve() in protected:
            raise ValueError(f"{key} doit être distinct des sources")


def generate(base, cfg, *, excel=False):
    """Valide, compose puis publie les deux pages du lot."""
    source_key = "workbook" if excel else "input"
    validate_config(cfg, source_key)
    paths = cfg["paths"]
    output = base / paths["output"]
    validate_destinations(base, source_key, output, paths)
    rows = source_rows(base, cfg, excel)
    display = {**cfg, "paths": {**paths, "input": paths[source_key]}}
    pages = build_pages(base, display, rows)
    output.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(prefix=".loadflow-", dir=output) as temp:
        files = stage_pages(Path(temp), output, pages, paths)
        replace_pages(files)
    for _, dest, _ in files:
        print(dest)
    return output / paths["dashboard"]


def read_config(path):
    """Lit le JSON UTF-8 et situe une éventuelle erreur de syntaxe."""
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"configuration {path} illisible : {exc}") from exc


def arguments(argv):
    """Définit les options de source et d’ouverture du navigateur."""
    parser = argparse.ArgumentParser(description="Génère les pages LOADFLOW.")
    parser.add_argument("config", type=Path, help="fichier de configuration")
    parser.add_argument(
        "--excel", action="store_true", help="lire le classeur configuré"
    )
    parser.add_argument(
        "--open", action="store_true", help="ouvrir le tableau de bord"
    )
    return parser.parse_args(argv)


def open_dashboard(path):
    """Ouvre le navigateur et indique si la demande a abouti."""
    try:
        if webbrowser.open(path.resolve().as_uri()):
            return 0
    except (OSError, webbrowser.Error):
        pass
    message = "Ouverture du navigateur impossible."
    print(f"{message} {path}", file=sys.stderr)
    return 1


def main(argv=None):
    """Affiche une erreur concise et renvoie un code d’échec exploitable."""
    args = arguments(argv)
    label = "Données ou paramètres invalides"
    try:
        cfg = read_config(args.config)
        labels = cfg.get("labels") if isinstance(cfg, dict) else None
        if isinstance(labels, dict) and isinstance(labels.get("invalid"), str):
            label = labels["invalid"] or label
        dashboard = generate(args.config.parent, cfg, excel=args.excel)
    except (ValueError, KeyError, ArithmeticError, OSError) as exc:
        print(f"{label} — {exc}", file=sys.stderr)
        return 1
    return open_dashboard(dashboard) if args.open else 0


if __name__ == "__main__":
    sys.exit(main())
