"""Contrôles prévisionnels indépendants du navigateur."""

import csv
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from pathlib import Path


@dataclass(frozen=True)
class Palette:
    code: str
    truck: str
    kg: Decimal
    m3: Decimal
    rank: int
    stop: int
    loaded: bool


def positive(value):
    """Refuse les mesures nulles, négatives ou non finies."""
    number = Decimal(str(value).replace(",", "."))
    if not number.is_finite() or number <= 0:
        raise ValueError(value)
    return number


def read_rows(path: Path, cfg):
    """Vérifie les identifiants et les relations avant agrégation."""
    rows = []
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for record in csv.DictReader(stream, delimiter=cfg["separator"]):
            code, truck = record["id"], record["truck"]
            rank = int(record["rank"] or 0)
            stop = int(record["stop"])
            flag = record["loaded"]
            if not code.strip() or code in seen or flag not in ("0", "1"):
                raise ValueError(code)
            if truck and (truck not in cfg["trips"] or rank < 1):
                raise ValueError(code)
            if stop < 1 or (not truck and (rank or flag == "1")):
                raise ValueError(code)
            seen.add(code)
            rows.append(make_palette(record, rank, stop))
    return rows


def make_palette(record, rank, stop):
    """Convertit les colonnes Excel en mesures exactes."""
    return Palette(
        record["id"],
        record["truck"],
        positive(record["kg"]),
        positive(record["m3"]),
        rank,
        stop,
        record["loaded"] == "1",
    )


def minutes(value):
    """Convertit une heure locale du jour simulé en minutes."""
    time = datetime.strptime(value, "%H:%M")
    return time.hour * 60 + time.minute


@dataclass
class Trip:
    code: str
    city: str
    time: str
    dock: str
    rows: list[Palette]
    kg: Decimal
    m3: Decimal
    weight: Decimal
    volume: Decimal
    issues: list[str]
    soon: bool

    @classmethod
    def evaluate(cls, code, rows, cfg):
        """Calcule les deux taux sur toutes les affectations."""
        kind, city, time, dock = cfg["trips"][code]
        limits = cfg["types"][kind]
        group = (p for p in rows if p.truck == code)
        items = sorted(group, key=lambda p: p.rank)
        kg = sum((p.kg for p in items), Decimal())
        m3 = sum((p.m3 for p in items), Decimal())
        weight = kg / positive(limits["kg"])
        volume = m3 / positive(limits["m3"])
        delay = minutes(time) - minutes(cfg["clock"])
        issues = controls(items, weight, volume, cfg)
        return cls(
            code,
            city,
            time,
            dock,
            items,
            kg,
            m3,
            weight,
            volume,
            issues,
            0 <= delay <= cfg["window_min"],
        )


def controls(items, weight, volume, cfg):
    """Conserve les anomalies simultanées et les ex æquo de livraison."""
    issues = []
    if weight > 1:
        issues.append("heavy")
    if volume > 1:
        issues.append("large")
    stops = [item.stop for item in items]
    ranks = [item.rank for item in items]
    if stops != sorted(
        stops, reverse=cfg["reverse_delivery"]
    ) or ranks != list(range(1, len(items) + 1)):
        issues.append("order")
    peak = max(weight, volume)
    if positive(cfg["warning"]) <= peak <= 1:
        issues.append("near")
    return issues


def summary(trips, cfg):
    """Distingue les palettes disponibles des affectations bloquées."""
    average = sum(t.weight for t in trips) / len(trips)
    return {
        "average": percent(average),
        "issues": sum(bool(t.issues) for t in trips),
        "ready": sum(
            not p.loaded for t in trips if not t.issues for p in t.rows
        ),
        "soon": sum(t.soon for t in trips),
    }


def percent(ratio):
    """Arrondit uniquement pour l'affichage."""
    return (
        f"{ratio:.1%}".replace(".", ",").replace("%", " %").replace(",0 ", " ")
    )


def stage(p, t):
    """Une alerte de tournée prime sur l'avancement individuel."""
    if not t:
        return "waiting"
    if t.issues:
        return "alert"
    return "loading" if p.loaded else "assigned"
