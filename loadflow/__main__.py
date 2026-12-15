"""Point d'entrée de la génération hors connexion."""

import json
import sys
from datetime import datetime
from pathlib import Path

from .domain import Trip, read_rows
from .render import Renderer


def generate(base, cfg):
    """Valide le jeu complet avant d'écrire les deux pages."""
    paths = cfg["paths"]
    if not cfg["trips"] or not 0 < cfg["warning"] <= 1:
        raise ValueError(cfg["labels"]["invalid"])
    rows = read_rows(base / paths["input"], cfg)
    trips = [Trip.evaluate(code, rows, cfg) for code in cfg["trips"]]
    trips.sort(key=lambda t: t.time)
    renderer = Renderer(base, cfg, trips)
    stamp = datetime.now().astimezone().strftime("%d/%m/%Y · %H:%M %z")
    pages = {"dashboard": renderer.dashboard(), "flow": renderer.flow(rows)}
    output = base / paths["output"]
    output.mkdir(exist_ok=True, parents=True)
    for name, content in pages.items():
        dest = output / paths[name]
        dest.write_text(renderer.page(name, content, stamp), encoding="utf-8")
        print(dest)


if __name__ == "__main__":
    path = Path(sys.argv[1])
    config = json.loads(path.read_text(encoding="utf-8"))
    try:
        generate(path.parent, config)
    except (ValueError, KeyError, ArithmeticError, OSError) as exc:
        sys.exit(f"{config['labels']['invalid']} — {exc}")
