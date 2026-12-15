"""Contrôles prévisionnels indépendants du navigateur."""

import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from re import fullmatch

CSV_COLUMNS = {"id", "truck", "kg", "m3", "rank", "stop", "loaded"}
ISSUE_KEYS = {"heavy", "large", "order", "near", "ok"}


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
    try:
        number = Decimal(str(value).replace(",", "."))
    except InvalidOperation as exc:
        raise ValueError(f"{value!r} doit être un nombre décimal") from exc
    if not number.is_finite() or number <= 0:
        raise ValueError(f"{value!r} doit être fini et strictement positif")
    return number


def read_rows(path: Path, cfg):
    """Lit l’en-tête et transmet les enregistrements à la validation."""
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(
            stream, delimiter=cfg["separator"], strict=True
        )
        try:
            validate_headers(reader.fieldnames)
            records = ((reader.reader.line_num, record) for record in reader)
            return read_palettes(records, cfg, path)
        except csv.Error as exc:
            line = reader.reader.line_num
            raise ValueError(
                f"{path}, ligne {line} : CSV invalide ({exc})"
            ) from exc
        except UnicodeDecodeError as exc:
            raise ValueError(f"{path} doit être encodé en UTF-8") from exc
        except HeaderError as exc:
            raise ValueError(f"{path}, ligne 1 : {exc}") from exc


class HeaderError(ValueError):
    """Un en-tête ne permet pas de reconnaître le contrat d’échange."""


def validate_headers(headers):
    """Exige les colonnes du contrat et refuse les noms répétés."""
    if not headers:
        raise HeaderError("en-tête absent")
    missing = CSV_COLUMNS.difference(headers)
    if missing:
        raise HeaderError(
            f"colonnes manquantes : {', '.join(sorted(missing))}"
        )
    if len(set(headers)) != len(headers):
        raise HeaderError("noms de colonnes en double")


def read_palettes(records, cfg, source):
    """Valide toutes les palettes et relie l’erreur à sa ligne source."""
    rows = []
    seen = set()
    for line, record in records:
        try:
            palette = parse_palette(record, cfg)
            identity = palette.code.casefold()
            if identity in seen:
                raise ValueError(f"identifiant en double {palette.code!r}")
        except ValueError as exc:
            raise ValueError(f"{source}, ligne {line} : {exc}") from exc
        seen.add(identity)
        rows.append(palette)
    return rows


def integer(value, field, minimum):
    """Lit un entier de saisie et indique le champ en cas d’erreur."""
    if not fullmatch(r"[+-]?[0-9]+", str(value)):
        raise ValueError(f"{field} doit être un entier")
    number = int(value)
    if number < minimum:
        raise ValueError(f"{field} doit être supérieur ou égal à {minimum}")
    return number


def measurement(record, field):
    """Nomme la colonne contenant une mesure invalide."""
    try:
        return positive(record[field])
    except ValueError as exc:
        raise ValueError(f"{field} : {exc}") from exc


def parse_palette(record, cfg):
    """Contrôle une ligne du contrat et construit sa palette."""
    if (
        None in record
        or None in record.values()
        or CSV_COLUMNS - record.keys()
    ):
        raise ValueError("nombre de colonnes incompatible avec l’en-tête")
    code = record["id"].strip()
    truck = record["truck"].strip()
    flag = record["loaded"].strip()
    if not code:
        raise ValueError("identifiant de palette vide")
    if flag not in ("0", "1"):
        raise ValueError("loaded doit valoir 0 ou 1")
    if truck and truck not in cfg["trips"]:
        raise ValueError(f"camion inconnu {truck!r}")
    rank = integer(record["rank"].strip() or "0", "rank", int(bool(truck)))
    if not truck and (rank or flag == "1"):
        raise ValueError("rang de pose ou chargement sans camion")
    stop = integer(record["stop"].strip(), "stop", 1)
    kg = measurement(record, "kg")
    m3 = measurement(record, "m3")
    return Palette(code, truck, kg, m3, rank, stop, flag == "1")


def minutes(value):
    """Convertit une heure locale du jour simulé en minutes."""
    if not isinstance(value, str) or not fullmatch(
        r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", value
    ):
        raise ValueError(f"heure {value!r} invalide au format HH:MM")
    hours, minute = value.split(":")
    return int(hours) * 60 + int(minute)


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
    missing: tuple[str, ...] = ()

    @classmethod
    def evaluate(cls, code, rows, cfg):
        """Calcule les deux taux sur toutes les affectations."""
        kind, city, time, dock = cfg["trips"][code]
        group = (p for p in rows if p.truck == code)
        items = sorted(group, key=lambda p: p.rank)
        kg = sum((p.kg for p in items), Decimal())
        m3 = sum((p.m3 for p in items), Decimal())
        max_kg, max_m3 = limits_for(kind, cfg)
        delay = minutes(time) - minutes(cfg["clock"])
        missing = missing_pallets(code, items, delay, cfg)
        issues = controls(items, (kg, m3), (max_kg, max_m3), cfg, missing)
        return cls(
            code,
            city,
            time,
            dock,
            items,
            kg,
            m3,
            kg / max_kg,
            m3 / max_m3,
            issues,
            0 <= delay <= cfg["window_min"],
            missing,
        )


def missing_pallets(code, items, delay, cfg):
    """Repère les palettes attendues qui manquent à l'heure du départ."""
    if delay > 0:
        return ()
    loaded = {item.code.casefold() for item in items if item.loaded}
    expected = cfg.get("expected_pallets", {}).get(code, [])
    return tuple(p for p in expected if p.casefold() not in loaded)


def limits_for(kind, cfg):
    """Renvoie les plafonds de masse et de volume du type."""
    limits = cfg["types"][kind]
    return positive(limits["kg"]), positive(limits["m3"])


def controls(items, totals, limits, cfg, missing=()):
    """Conserve les anomalies simultanées et les ex æquo de livraison."""
    kg, m3 = totals
    max_kg, max_m3 = limits
    issues = []
    if kg > max_kg:
        issues.append("heavy")
    if m3 > max_m3:
        issues.append("large")
    stops = [item.stop for item in items]
    ranks = [item.rank for item in items]
    if stops != sorted(
        stops, reverse=cfg["reverse_delivery"]
    ) or ranks != list(range(1, len(items) + 1)):
        issues.append("order")
    if kg <= max_kg and m3 <= max_m3:
        warning = positive(cfg["warning"])
        if kg >= warning * max_kg or m3 >= warning * max_m3:
            issues.append("near")
    if missing:
        issues.append("absent")
    return issues


def primary_issue(t, cfg):
    """Renvoie le contrôle le plus urgent et sa priorité configurée."""
    active = t.issues or ["ok"]
    for level, issues in enumerate(cfg["priority_order"], 1):
        for issue in issues:
            if issue in active:
                return level, issue
    raise ValueError(f"priorité non configurée pour {', '.join(active)}")


def priority(t, cfg):
    """Renvoie le niveau d’urgence, où 1 est la priorité maximale."""
    return primary_issue(t, cfg)[0]


def action(t, cfg):
    """Renvoie la clé de libellé associée au contrôle prioritaire."""
    return cfg["actions"][primary_issue(t, cfg)[1]]


def remaining(t, cfg):
    """Renvoie les capacités restantes signées en kg et m³."""
    max_kg, max_m3 = limits_for(cfg["trips"][t.code][0], cfg)
    return max_kg - t.kg, max_m3 - t.m3


def summary(trips, cfg):
    """Distingue les palettes disponibles des affectations bloquées."""
    average = (
        sum((t.weight for t in trips), Decimal()) / len(trips)
        if trips
        else Decimal()
    )
    return {
        "average": percent(average),
        "issues": sum(bool(t.issues) for t in trips),
        "ready": sum(
            not p.loaded for t in trips if not t.issues for p in t.rows
        ),
        "soon": sum(t.soon for t in trips),
    }


def overview(rows, trips, cfg):
    """Compte les volumes de flotte et les palettes par état."""
    clock = minutes(cfg["clock"])
    return {
        "palettes": len(rows),
        "trucks": len(trips),
        "loaded": sum(p.loaded for p in rows),
        "to_load": sum(not p.loaded for p in rows),
        "unassigned": sum(not p.truck for p in rows),
        "departed": sum(minutes(t.time) <= clock for t in trips),
        "active": sum(bool(t.rows) for t in trips),
    }


def stage_counts(rows, trips):
    """Répartit les palettes selon les quatre étapes du flux."""
    lookup = {t.code: t for t in trips}
    counts = {key: 0 for key in ("waiting", "assigned", "loading", "alert")}
    for p in rows:
        counts[stage(p, lookup.get(p.truck))] += 1
    return counts


def truck_counts(rows, trips):
    """Compte les palettes par tournée puis celles sans affectation."""
    counts = [(t.code, sum(p.truck == t.code for p in rows)) for t in trips]
    spare = sum(not p.truck for p in rows)
    if spare:
        counts.append(("", spare))
    return counts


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
