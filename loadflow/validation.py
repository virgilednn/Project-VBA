"""Vérification des paramètres nécessaires à la génération."""

import ntpath
from pathlib import PureWindowsPath

from .domain import ISSUE_KEYS, limits_for, minutes, positive

OPTION_KEYS = (
    "output",
    "dashboard",
    "flow",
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

UI_LABEL_KEYS = frozenset(
    {
        "brand",
        "tagline",
        "school_caption",
        "school_alt",
        "dashboard",
        "flow",
        "demo",
        "time",
        "generated",
        "source",
        "operations",
        "skip_to_content",
        "dashboard_intro",
        "flow_intro",
        "operation_clock",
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
        "builder_object_palettes",
        "builder_object_trucks",
        "builder_dimension",
        "builder_measure",
        "builder_chart",
        "builder_filter",
        "builder_name",
        "builder_name_placeholder",
        "builder_add",
        "builder_reset",
        "builder_remove",
        "builder_empty",
        "builder_gallery",
        "builder_gallery_empty",
        "builder_all",
        "builder_auto_title",
        "builder_added",
        "builder_removed",
        "chart_bar",
        "chart_hbar",
        "chart_donut",
        "chart_line",
        "dim_truck",
        "dim_city",
        "dim_stage",
        "dim_load",
        "dim_dock",
        "dim_time",
        "dim_type",
        "dim_control",
        "measure_count",
        "measure_kg",
        "measure_m3",
        "measure_palettes",
        "measure_loaded",
        "fleet_title",
        "fleet_hint",
        "registry_title",
        "registry_hint",
        "palette",
        "type",
        "load",
        "capacity",
        "progress",
        "slot_note",
        "trip_pallets",
        "no_palette",
        "open_flow",
    }
)


def mapping(cfg, key):
    """Exige un objet JSON non vide pour une section de configuration."""
    data = cfg.get(key)
    if not isinstance(data, dict) or not data:
        raise ValueError(f"{key} doit être un objet JSON non vide")
    return data


def valid_text(value):
    """Vérifie qu’un libellé, une référence ou un chemin contient du texte."""
    return isinstance(value, str) and bool(value.strip())


def validate_options(cfg):
    """Contrôle le séparateur, l’heure simulée et les seuils."""
    separator = cfg.get("separator")
    if (
        not isinstance(separator, str)
        or len(separator) != 1
        or separator in '\0\r\n"'
    ):
        raise ValueError("separator doit être un caractère séparateur CSV")
    try:
        minutes(cfg.get("clock"))
    except ValueError as exc:
        raise ValueError(f"clock : {exc}") from exc
    window = cfg.get("window_min")
    if type(window) is not int or window < 0:
        raise ValueError("window_min doit être un entier positif ou nul")
    if type(cfg.get("reverse_delivery")) is not bool:
        raise ValueError("reverse_delivery doit être vrai ou faux")
    try:
        warning = positive(cfg.get("warning"))
        if warning > 1:
            raise ValueError("le seuil dépasse 100 %")
    except ValueError as exc:
        raise ValueError(f"warning invalide : {exc}") from exc


def validate_fleet(cfg):
    """Contrôle toutes les limites de véhicule et références de tournée."""
    types = mapping(cfg, "types")
    for kind, limits in types.items():
        if not valid_text(kind) or not isinstance(limits, dict):
            raise ValueError(f"configuration du type {kind!r} invalide")
        try:
            limits_for(kind, cfg)
        except (KeyError, ValueError) as exc:
            raise ValueError(f"limites du type {kind!r} : {exc}") from exc
    for code, trip in mapping(cfg, "trips").items():
        if (
            not valid_text(code)
            or code.strip() != code
            or not isinstance(trip, list)
            or len(trip) != 4
            or not all(map(valid_text, trip))
        ):
            raise ValueError(f"configuration de la tournée {code!r} invalide")
        if trip[0] not in types:
            raise ValueError(f"type {trip[0]!r} inconnu pour {code}")
        try:
            minutes(trip[2])
        except ValueError as exc:
            raise ValueError(f"tournée {code} : {exc}") from exc


def validate_paths(cfg, source_key):
    """Vérifie les chemins nécessaires et les noms des deux pages liées."""
    paths = mapping(cfg, "paths")
    for key in (source_key, *OPTION_KEYS):
        if not valid_text(paths.get(key)) or "\0" in paths[key]:
            raise ValueError(f"chemin {key!r} absent ou invalide")
    names = [paths["dashboard"], paths["flow"]]
    if not all(portable_html_name(name) for name in names):
        raise ValueError("dashboard et flow exigent des noms HTML portables")
    if names[0].casefold() == names[1].casefold():
        raise ValueError("dashboard et flow doivent avoir des noms distincts")


def portable_html_name(name):
    """Accepte un nom HTML valide sous macOS et Windows."""
    return (
        name.lower().endswith(".html")
        and not windows_reserved(name)
        and not any(c in '<>:"/\\|?*' or ord(c) < 32 for c in name)
        and bool(name[:-5].strip())
    )


def windows_reserved(name):
    """Détecte les noms de périphérique avec la version de Python active."""
    if hasattr(ntpath, "isreserved"):
        return ntpath.isreserved(name)
    return PureWindowsPath(name).is_reserved()


def validate_manifest(cfg):
    """Contrôle le manifeste optionnel et l’unicité des attendus."""
    manifest = cfg.get("expected_pallets", {})
    if not isinstance(manifest, dict):
        raise ValueError("expected_pallets doit être un objet par tournée")
    seen = set()
    for code, items in manifest.items():
        if code not in cfg["trips"]:
            raise ValueError(f"tournée du manifeste inconnue {code!r}")
        if not isinstance(items, list) or not all(map(valid_text, items)):
            raise ValueError(f"liste de palettes attendue pour {code}")
        for item in items:
            identity = item.casefold()
            if identity in seen or item.strip() != item:
                raise ValueError(
                    f"palette attendue répétée ou invalide {item!r}"
                )
            seen.add(identity)


def priority_keys(cfg):
    """Valide le classement et conserve les états métier configurés."""
    order = cfg.get("priority_order")
    if not isinstance(order, list) or any(
        not isinstance(level, list)
        or not level
        or not all(isinstance(issue, str) for issue in level)
        for level in order
    ):
        raise ValueError("priority_order doit définir des niveaux non vides")
    keys = [issue for level in order for issue in level]
    valid_sets = [ISSUE_KEYS | {"absent"}]
    if not cfg.get("expected_pallets"):
        valid_sets.append(ISSUE_KEYS)
    if set(keys) not in valid_sets or len(keys) != len(set(keys)):
        raise ValueError(
            "priority_order doit classer chaque contrôle une fois"
        )
    if order[-1] != ["ok"]:
        raise ValueError("le dernier niveau de priority_order doit être ok")
    return set(keys)


def validate_ui_labels(labels):
    """Exige les libellés des composants d'interface générés."""
    missing = UI_LABEL_KEYS.difference(labels)
    if missing:
        raise ValueError(
            f"libellés d'interface absents : {', '.join(sorted(missing))}"
        )


def validate_priorities(cfg):
    """Exige un niveau, un libellé et une action par état de contrôle."""
    keys = priority_keys(cfg)
    labels = mapping(cfg, "labels")
    if not all(map(valid_text, labels.values())):
        raise ValueError("chaque libellé de labels doit contenir du texte")
    validate_ui_labels(labels)
    required = keys | {
        f"priority_{i}" for i in range(1, len(cfg["priority_order"]) + 1)
    }
    if "absent" in keys:
        required.add("expected_not_loaded")
    if missing := required - labels.keys():
        raise ValueError(f"libellés absents : {', '.join(sorted(missing))}")
    actions = mapping(cfg, "actions")
    for issue in sorted(keys):
        key = actions.get(issue)
        if not valid_text(key) or key not in labels:
            raise ValueError(f"action pour {issue!r} absente de labels")


def validate_config(cfg, source_key):
    """Vérifie la configuration avant toute lecture et écriture de lot."""
    if not isinstance(cfg, dict):
        raise ValueError("la configuration doit être un objet JSON")
    validate_options(cfg)
    validate_fleet(cfg)
    validate_paths(cfg, source_key)
    validate_manifest(cfg)
    validate_priorities(cfg)
