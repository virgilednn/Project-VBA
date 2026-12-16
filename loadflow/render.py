"""Composition des instantanés HTML avec ressources incorporées."""

import json
from base64 import b64encode
from html import escape
from string import Template
from urllib.parse import quote

from .domain import (
    action,
    overview,
    percent,
    primary_issue,
    priority,
    remaining,
    stage,
    stage_counts,
    summary,
    truck_counts,
)


def safe(value):
    """Échappe les textes provenant du CSV ou de la configuration."""
    return escape(str(value))


def measure(value):
    """Présente les mesures avec la virgule décimale et les milliers."""
    grouped = f"{value:,f}".replace(",", " ")
    return grouped.replace(".", ",").replace("-", "−")


DIMENSION_LABELS = {
    "camion": "dim_truck",
    "ville": "dim_city",
    "etape": "dim_stage",
    "chargement": "dim_load",
    "quai": "dim_dock",
    "depart": "dim_time",
    "type": "dim_type",
    "controle": "dim_control",
    "priorite": "priority",
}

REGISTRY_KEYS = (
    "palette",
    "truck",
    "destination",
    "rank",
    "stop",
    "weight",
    "volume",
    "status",
)
PERIODIC_RELOAD_JS = (
    "var m=document.querySelector('meta[http-equiv=refresh]');"
    "function stop(){if(m)m.remove();}"
    "addEventListener('pointerdown',stop,{once:true,capture:true});"
    "addEventListener('keydown',stop,{once:true,capture:true});"
)
LIVE_RELOAD_JS = (
    "var away=false;"
    "addEventListener('blur',function(){away=true});"
    "addEventListener('visibilitychange',function(){"
    "if(document.hidden)away=true});"
    "addEventListener('focus',function(){"
    "if(away)setTimeout(function(){location.reload()},1000)});"
)
ISO_BOX_BASE = (
    '<path class="iso-wood-base" '
    'd="M0 -7 75-29 105-13 30 9v6L0 0Z"/>'
    '<path class="iso-wood-side" d="M30 9 105-13v6L30 15Z"/>'
)
ISO_BOX_FACES = (
    '<path class="iso-box-left" d="M0 -7V-62L30-46V9Z"/>'
    '<path class="iso-box-right" d="M30 9V-46L105-68V-13Z"/>'
    '<path class="iso-box-shade" d="M30 9V-46L105-68V-13Z"/>'
    '<path class="iso-box-top" d="M0 -62 75-84 105-68 30-46Z"/>'
)
ISO_BOX_DETAILS = (
    '<path class="iso-box-sheen" d="M4 -60 12 -57 12 7 4 4Z"/>'
    '<path class="iso-box-sheen" d="M41 -49 56 -54 56 1 41 6Z"/>'
    '<path class="iso-box-plank" '
    'd="M10 -56.7 85 -78.7M20 -51.3 95 -73.3"/>'
    '<path class="iso-box-strap" '
    'd="M14 -1V-54L89 -76M52 2V-52L22 -68M84 -7V-62L54 -78"/>'
    '<path class="iso-box-label" d="M35 -40 51 -44 51 -31 35 -27Z"/>'
    '<path class="iso-box-barcode" '
    'd="M38 -37v7M41 -38v7M44 -39v7M47 -40v6"/>'
)
ISO_BOX_HATCH = (
    '<path class="iso-hatch-overlay" fill="url(#hatch{i})" '
    'd="M0 -7V-62L30-46V9Z"/>'
    '<path class="iso-hatch-overlay" fill="url(#hatch{i})" '
    'd="M30 9V-46L105-68V-13Z"/>'
    '<path class="iso-hatch-overlay" fill="url(#hatch{i})" '
    'd="M0 -62 75-84 105-68 30-46Z"/>'
)


def option(value, label):
    """Produit une option dont le texte est déjà échappé."""
    return f'<option value="{safe(value)}">{label}</option>'


class Renderer:
    reload_seconds = None
    live_reload = False

    def __init__(self, base, cfg, trips, rows=()):
        """Charge les ressources locales une seule fois."""
        self.base = base
        self.cfg = cfg
        self.labels = {k: safe(v) for k, v in cfg["labels"].items()}
        self.trips = trips
        self.rows = list(rows)
        paths = cfg["paths"]
        keys = (
            "layout",
            "style",
            "logo",
            "truck",
            "script",
            "scene_style",
            "charts_style",
            "scene_script",
            "charts_script",
            "theme_script",
        )
        self.assets = {
            k: (base / paths[k]).read_text(encoding="utf-8") for k in keys
        }

    def badge(self, t):
        """Affiche séparément chaque contrôle du moteur."""
        tones = {"ok": "good", "near": "caution", "order": "caution"}
        return (
            '<span class="badges">'
            + "".join(
                f'<span class="badge {tones.get(k, "bad")}">'
                f"{self.labels[k]}</span>"
                for k in t.issues or ["ok"]
            )
            + "</span>"
        )

    def iso_box(self, i, state, code):
        """Dessine une palette isométrique avec code et hachures prévues."""
        text = (
            f'<text class="iso-box-code" x="52" y="-61" '
            f'text-anchor="middle">{safe(code)}</text>'
        )
        parts = ISO_BOX_BASE + ISO_BOX_FACES + ISO_BOX_DETAILS + text
        if state == "planned":
            parts += ISO_BOX_HATCH.format(i=i)
        return parts

    def scene_slot(self, i, n, p):
        """Positionne une palette ou une place du schéma isométrique."""
        x = 50 + (3 - n // 3) * 79 + n % 3 * 35
        y = 189 - (3 - n // 3) * 23 + n % 3 * 19
        label = self.labels["free"]
        state, attrs = "free", ' aria-hidden="true"'
        body = f'<use href="#slot{i}" x="{x}" y="{y}"/>'
        if p:
            state = self.palette_state(p)
            label = f"{safe(p.code)} · {self.labels[state]}"
            attrs = (
                f' data-scene-palette="{n}" role="button" tabindex="0"'
                f' aria-label="{label}" aria-controls="details-{i}"'
                f' aria-pressed="{str(n == 0).lower()}"'
            )
            body = (
                f'<g transform="translate({x} {y})">'
                f"{self.iso_box(i, state, p.code)}</g>"
            )
        return f'<g class="{state}"{attrs}><title>{label}</title>{body}</g>'

    def scene(self, i, t):
        """Affiche douze places indicatives du fond vers la porte."""
        slots = (
            self.scene_slot(i, n, t.rows[n] if n < len(t.rows) else None)
            for n in range(12)
        )
        return Template(self.assets["truck"]).substitute(
            i=i, boxes="".join(slots), preview=self.labels["preview"]
        )

    def palette_state(self, p):
        """Nomme l'état physique fourni par la donnée de la palette."""
        return "loaded" if p.loaded else "planned"

    def plan_slot(self, i, n, p):
        """Propose une case sélectionnable dans le plan de dessus."""
        if not p:
            label = self.labels["free"]
            return (
                f'<span class="free" role="img" aria-label="{label}">—</span>'
            )
        state = self.palette_state(p)
        name = f"{safe(p.code)} · {self.labels[state]}"
        return (
            f'<button type="button" class="{state}" data-palette="{n}" '
            f'aria-label="{name}" aria-controls="details-{i}" '
            f'aria-pressed="{str(n == 0).lower()}">'
            f"{p.rank}</button>"
        )

    def plan(self, i, t):
        """Présente le plan de dessus suivant les mêmes positions."""
        slots = "".join(
            self.plan_slot(i, n, t.rows[n] if n < len(t.rows) else None)
            for n in range(max(12, len(t.rows)))
        )
        return (
            f'<div class="top-plan"><span>{self.labels["cab"]}</span>'
            f'<div class="plan-slots">{slots}</div>'
            f"<span>{self.labels['door']}</span></div>"
        )

    def scene3d_face(self, name, code=""):
        """Compose une face du volume 3D, avec son code si nécessaire."""
        text = f"<b>{safe(code)}</b>" if code else ""
        return f'<span class="face3d face3d-{name}">{text}</span>'

    def scene3d_pallet(self, i, n, p):
        """Dessine une palette présente dans la scène 3D."""
        state = self.palette_state(p)
        name = f"{safe(p.code)} · {self.labels[state]}"
        faces = "".join(
            self.scene3d_face(k, p.code if k in ("front", "top") else "")
            for k in ("front", "back", "left", "right", "top", "bottom")
        )
        return (
            f'<div class="pallet3d {state}" data-3d-palette="{n}" '
            f'style="--col:{n % 3};--row:{n // 3}" role="button" '
            f'tabindex="0" aria-label="{name}" aria-controls="details-{i}" '
            f'aria-pressed="{str(n == 0).lower()}">{faces}</div>'
        )

    def scene3d_slot(self, n):
        """Réserve un emplacement libre dans la scène 3D."""
        return (
            f'<div class="slot3d" aria-hidden="true" '
            f'style="--col:{n % 3};--row:{n // 3}"></div>'
        )

    def scene3d_toolbar(self, i):
        """Construit la barre d'outils de la scène 3D."""
        labels = self.labels
        return (
            '<div class="scene3d-bar">'
            f'<span class="scene3d-hint" id="scene3d-hint-{i}">'
            f"{labels['view_3d_hint']}</span>"
            '<div class="scene3d-tools"><label class="scene3d-zoom">'
            f'{labels["zoom"]}<input type="range" min="0.7" max="1.5" '
            f'step="0.05" value="1" data-3d-zoom '
            f'aria-label="{labels["zoom"]}"></label>'
            '<button type="button" class="scene3d-reset" '
            f"data-3d-reset>{labels['reset_view']}</button></div></div>"
        )

    def scene3d_undercarriage(self):
        """Dessine l'ombre, le châssis, le pare-chocs et les roues."""
        rails = "".join(
            f'<span class="truck3d-rail truck3d-rail-{side}" '
            'aria-hidden="true"></span>'
            for side in ("left", "right")
        )
        wheels = "".join(
            f'<span class="truck3d-wheel truck3d-wheel-{side} '
            f'truck3d-wheel-{axle}" aria-hidden="true"></span>'
            for side in ("left", "right")
            for axle in ("front", "rear")
        )
        axles = "".join(
            f'<span class="truck3d-axle truck3d-axle-{axle}" '
            'aria-hidden="true"></span>'
            for axle in ("front", "rear")
        )
        return (
            '<div class="truck3d-ground" aria-hidden="true"></div>'
            f'<div class="truck3d-chassis" aria-hidden="true">{rails}'
            '<span class="truck3d-bumper" aria-hidden="true"></span></div>'
            '<div class="truck3d-wheels" aria-hidden="true">'
            f"{wheels}{axles}</div>"
        )

    def scene3d_arches(self):
        """Place les arceaux de la caisse au-dessus des palettes."""
        depths = (-145, -72, 0, 72, 145)
        arches = "".join(
            f'<span class="truck3d-arch" style="--az:{z}px"></span>'
            for z in depths
        )
        return f'<div class="truck3d-arches" aria-hidden="true">{arches}</div>'

    def scene3d_cab(self):
        """Compose la cabine : vitrage, calandre, phares, rétroviseurs."""
        return (
            '<div class="truck3d-cab" aria-hidden="true">'
            '<span class="cab-roof"></span>'
            '<span class="cab-side cab-side-left"></span>'
            '<span class="cab-side cab-side-right"></span>'
            '<span class="cab-windshield"></span>'
            '<span class="cab-grille"></span>'
            '<span class="cab-lamp cab-lamp-left"></span>'
            '<span class="cab-lamp cab-lamp-right"></span>'
            '<span class="cab-bumper"></span>'
            '<span class="cab-mirror cab-mirror-left"></span>'
            '<span class="cab-mirror cab-mirror-right"></span>'
            f'<span class="cab-label">{self.labels["cab"]}</span>'
            "</div>"
        )

    def scene3d_truck(self, slots):
        """Assemble le camion détaillé, la caisse et ses emplacements."""
        shell = "".join(
            f'<div class="truck3d-face truck3d-{k}" aria-hidden="true"></div>'
            for k in ("floor", "back", "front", "left", "right")
        )
        return (
            '<div class="truck3d">'
            f"{self.scene3d_undercarriage()}{shell}"
            f"{self.scene3d_arches()}{self.scene3d_cab()}"
            f"{slots}</div>"
        )

    def scene3d(self, i, t):
        """Compose la scène 3D du camion et ses douze emplacements."""
        labels = self.labels
        slots = "".join(
            self.scene3d_pallet(i, n, t.rows[n])
            if n < len(t.rows)
            else self.scene3d_slot(n)
            for n in range(12)
        )
        return (
            '<div class="scene3d" data-scene3d>'
            f"{self.scene3d_toolbar(i)}"
            '<div class="scene3d-viewport" data-3d-viewport tabindex="0" '
            f'role="region" aria-describedby="scene3d-hint-{i}" '
            f'aria-label="{labels["preview"]} · '
            f'{safe(t.city)}"><div class="scene3d-stage" '
            'style="--rx:-18deg;--ry:-32deg;--zoom:1">'
            f"{self.scene3d_truck(slots)}</div>"
            '<span class="scene3d-door-label" aria-hidden="true">'
            f"{labels['door']}</span></div></div>"
        )

    def palette_row(self, i, n, p):
        """Produit une ligne de tableau pour une palette du camion."""
        state = self.palette_state(p)
        labels = self.labels
        return (
            '<tr><td><button type="button" class="row-select" '
            f'data-table-palette="{n}" '
            f'aria-pressed="{str(n == 0).lower()}" '
            f'aria-controls="details-{i}">{safe(p.code)}</button></td>'
            f"<td>{p.rank}</td><td>{p.stop}</td>"
            f"<td>{measure(p.kg)} {labels['unit']}</td>"
            f"<td>{measure(p.m3)} {labels['cube']}</td>"
            f'<td><span class="badge {state}">{labels[state]}</span></td></tr>'
        )

    def palette_table(self, i, t):
        """Présente les palettes du camion sous forme de tableau."""
        labels = self.labels
        if not t.rows:
            return f'<p class="empty">{labels["empty"]}</p>'
        heads = ("palette", "rank", "stop", "weight", "volume", "load")
        head = "".join(f'<th scope="col">{labels[k]}</th>' for k in heads)
        body = "".join(self.palette_row(i, n, p) for n, p in enumerate(t.rows))
        return (
            '<div class="palette-table-wrap" tabindex="0" role="region" '
            f'aria-label="{labels["palette"]} · {safe(t.code)}">'
            '<table class="data-table palette-table">'
            f"<thead><tr>{head}</tr></thead>"
            f"<tbody>{body}</tbody></table></div>"
        )

    def view_button(self, view, panel, label, i, active):
        """Écrit un onglet de vue avec son état initial."""
        pressed = str(active).lower()
        return (
            f'<button type="button" data-view="{view}" '
            f'aria-pressed="{pressed}" aria-controls="{panel}-{i}">'
            f"{label}</button>"
        )

    def view_tabs(self, i, entries):
        """Assemble les onglets de vue à partir de leurs descriptions."""
        buttons = "".join(
            self.view_button(view, panel, self.labels[key], i, active)
            for view, panel, key, active in entries
        )
        return (
            '<div class="views" role="group" '
            f'aria-label="{self.labels["views"]}">{buttons}</div>'
        )

    def view_panel(self, view, i, html, hidden=False):
        """Enveloppe une vue dans son panneau adressable."""
        flag = " hidden" if hidden else ""
        prefix = "view" if view == "3d" else ""
        return (
            f'<div data-view-panel="{view}" id="{prefix}{view}-{i}"{flag}>'
            f"{html}</div>"
        )

    def views_compact(self, i, t):
        """Réduit les vues au plan et au tableau pour un camion chargé."""
        entries = [
            ("plan", "plan", "top_view", True),
            ("table", "table", "view_table", False),
        ]
        table = self.palette_table(i, t)
        return (
            f"{self.view_tabs(i, entries)}"
            f"{self.view_panel('plan', i, self.plan(i, t))}"
            f"{self.view_panel('table', i, table, True)}"
        )

    def views(self, i, t):
        """Propose les vues 3D, isométrique, plan et tableau."""
        if len(t.rows) > 12:
            return self.views_compact(i, t)
        entries = (
            ("3d", "view3d", "view_3d", True),
            ("iso", "iso", "isometric", False),
            ("plan", "plan", "top_view", False),
            ("table", "table", "view_table", False),
        )
        return (
            f"{self.view_tabs(i, entries)}"
            f"{self.view_panel('3d', i, self.scene3d(i, t))}"
            f"{self.view_panel('iso', i, self.scene(i, t), True)}"
            f"{self.view_panel('plan', i, self.plan(i, t), True)}"
            f"{self.view_panel('table', i, self.palette_table(i, t), True)}"
        )

    def facts(self, values, css):
        """Compose une liste de mesures et leurs libellés."""
        return (
            f'<dl class="{css}">'
            + "".join(
                f"<div><dt>{self.labels[key]}</dt><dd>{value}</dd></div>"
                for key, value in values
            )
            + "</dl>"
        )

    def palette_facts(self, p):
        """Prépare les mesures pour la fiche individuelle."""
        return self.facts(
            [
                ("rank", p.rank or "—"),
                ("stop", p.stop),
                ("weight", f"{measure(p.kg)} {self.labels['unit']}"),
                ("volume", f"{measure(p.m3)} {self.labels['cube']}"),
            ],
            "palette-facts",
        )

    def inspection(self, i, t):
        """Prérend chaque fiche et associe le sélecteur au bon camion."""
        labels = self.labels
        if not t.rows:
            return f'<p class="empty">{labels["empty"]}</p>'
        options = "".join(
            option(n, safe(p.code)) for n, p in enumerate(t.rows)
        )
        details = "".join(
            f'<div data-palette-detail="{n}"{" hidden" if n else ""}>'
            f'<span class="badge {self.palette_state(p)}">'
            f"{labels[self.palette_state(p)]}</span>"
            f"{self.palette_facts(p)}</div>"
            for n, p in enumerate(t.rows)
        )
        return (
            '<div class="inspection"><label>'
            f"{labels['select_palette']}"
            f'<select data-palette-select aria-controls="details-{i}">'
            f"{options}</select></label>"
            f'<div class="detail" id="details-{i}" aria-live="polite">'
            f"{details}</div></div>"
        )

    def totals(self, t):
        """Formate les marges calculées sur les affectations."""
        kg, m3 = remaining(t, self.cfg)
        return self.facts(
            [
                ("loading_units", len(t.rows)),
                ("mass_remaining", f"{measure(kg)} {self.labels['unit']}"),
                ("volume_remaining", f"{measure(m3)} {self.labels['cube']}"),
            ],
            "totals",
        )

    def missing_pallets(self, t):
        """Identifie les palettes attendues en retard pour cette tournée."""
        if not t.missing:
            return ""
        names = ", ".join(map(safe, t.missing))
        label = self.labels["expected_not_loaded"]
        return (
            f'<p class="missing-pallets">{label} <strong>{names}</strong></p>'
        )

    def panel(self, i, t):
        """Groupe plan, légende, capacité et inspection du camion."""
        labels = self.labels
        legend = "".join(
            f'<span><i class="swatch {k}"></i>{labels[k]}</span>'
            for k in ("loaded", "planned", "free")
        )
        hide = " hidden" if i else ""
        return (
            f'<article data-trip="{i}" id="trip-{i}"{hide}>'
            f'<div class="panel-head"><div><h2 tabindex="-1">'
            f"{labels['preview']}</h2><p>{safe(t.city)} · "
            f"{labels['dock']} {safe(t.dock)} · {safe(t.time)}</p></div>"
            f"<code>{safe(t.code)}</code></div>"
            f'<div class="scene">{self.views(i, t)}'
            f'<div class="legend">{legend}</div></div>'
            f'<p class="scene-note">{labels["note"]}</p>'
            f"{self.totals(t)}{self.missing_pallets(t)}"
            f"{self.inspection(i, t)}</article>"
        )

    def gauge(self, key, value, exceeded):
        """Distingue visuellement une limite dépassée de sa jauge pleine."""
        status = " exceeded" if exceeded else ""
        return (
            f'<span class="gauge {key}{status}">'
            f"<span>{self.labels[key]}</span>"
            f'<span class="track" aria-hidden="true">'
            f'<span style="width:{min(value, 1):.2%}"></span></span>'
            f"<strong>{percent(value)}</strong></span>"
        )

    def bar(self, i, t):
        """Produit un sélecteur accessible et deux jauges distinctes."""
        gauges = self.gauge("weight", t.weight, "heavy" in t.issues)
        gauges += self.gauge("volume", t.volume, "large" in t.issues)
        return (
            f'<button data-trip="{i}" type="button" class="trip-button" '
            f'aria-pressed="{str(i == 0).lower()}" aria-controls="trip-{i}">'
            f'<span class="trip-head"><span><code>{safe(t.code)}</code>'
            f"<strong>{safe(t.city)}</strong></span>"
            f'<time datetime="{safe(t.time)}">{safe(t.time)}</time>'
            f"</span>{self.badge(t)}{gauges}</button>"
        )

    def control_row(self, i, t):
        """Expose le niveau et l'action fournis par le moteur."""
        level = priority(t, self.cfg)
        cells = (
            f'<span class="priority level-{level}">'
            f"{self.labels[f'priority_{level}']}</span>",
            f'<a href="#loading-plan" data-trip-target="{i}">'
            f"<code>{safe(t.code)}</code> {safe(t.city)}</a>",
            safe(t.time),
            safe(t.dock),
            self.badge(t) + self.missing_pallets(t),
            self.labels[action(t, self.cfg)],
        )
        values = "".join(f"<td>{value}</td>" for value in cells)
        return f"<tr>{values}</tr>"

    def control_table(self):
        """Affiche toutes les tournées selon le niveau puis le départ."""
        labels = self.labels
        keys = ("priority", "truck", "departure", "dock", "status", "action")
        heads = "".join(f'<th scope="col">{labels[k]}</th>' for k in keys)
        ordered = sorted(
            enumerate(self.trips),
            key=lambda trip: (priority(trip[1], self.cfg), trip[1].time),
        )
        rows = "".join(self.control_row(i, t) for i, t in ordered)
        return (
            f'<section class="schedule panel" aria-labelledby="controls">'
            f'<h2 id="controls">{labels["controls_title"]}</h2>'
            f"<p>{labels['controls_hint']}</p>"
            '<div class="table-wrap" tabindex="0" role="region" '
            'aria-labelledby="controls">'
            f"<table><thead><tr>{heads}</tr></thead>"
            f"<tbody>{rows}</tbody></table></div></section>"
        )

    def chart_bar(self, label, count, peak, index):
        """Produit une barre proportionnelle pour un graphique par défaut."""
        width = count / peak * 100 if peak else 0
        css = f"c{index % 4 + 1}"
        return (
            f'<li><span class="bar-label">{label}</span>'
            f'<span class="bar-track"><span class="bar-fill {css}" '
            f'style="width:{width:.1f}%"></span></span>'
            f'<b class="bar-value">{count}</b></li>'
        )

    def chart_card(self, title, entries):
        """Assemble une carte de graphique par défaut."""
        peak = max((count for _, count in entries), default=0)
        bars = "".join(
            self.chart_bar(label, count, peak, n)
            for n, (label, count) in enumerate(entries)
        )
        return (
            f'<article class="chart-card"><h3>{title}</h3>'
            f'<ul class="chart-bars">{bars}</ul></article>'
        )

    def stage_entries(self):
        """Prépare les compteurs par étape dans l'ordre du flux."""
        counts = stage_counts(self.rows, self.trips)
        return [
            (self.labels[key], counts[key])
            for key in ("waiting", "assigned", "loading", "alert")
        ]

    def truck_entries(self):
        """Prépare les compteurs par camion et hors affectation."""
        lookup = {t.code: t for t in self.trips}
        labels = self.labels
        entries = []
        for code, count in truck_counts(self.rows, self.trips):
            if code and code in lookup:
                label = f"{safe(code)} · {safe(lookup[code].city)}"
            else:
                label = labels["missing"]
            entries.append((label, count))
        return entries

    def charts(self):
        """Compose les analyses par défaut calculées en Python."""
        labels = self.labels
        stage = self.chart_card(labels["stage_chart"], self.stage_entries())
        truck = self.chart_card(labels["truck_chart"], self.truck_entries())
        return (
            '<section class="panel charts" id="analysis" '
            'aria-labelledby="charts-title"><div class="section-head"><div>'
            f'<h2 id="charts-title">{labels["charts_title"]}</h2>'
            f"<p>{labels['charts_hint']}</p></div></div>"
            f'<div class="charts-grid">{stage}{truck}</div></section>'
        )

    def builder_select(self, key, label_key):
        """Écrit un sélecteur vide alimenté par le script des graphiques."""
        labels = self.labels
        return (
            f"<label>{labels[label_key]}<select data-builder-{key}>"
            "</select></label>"
        )

    def builder_title_field(self):
        """Écrit le champ de titre personnalisé du graphique."""
        labels = self.labels
        return (
            '<label class="builder-title-field">'
            f'{labels["builder_name"]}<input type="text" '
            f'data-builder-title maxlength="80" '
            f'placeholder="{labels["builder_name_placeholder"]}"></label>'
        )

    def builder_actions(self):
        """Écrit les boutons d'ajout et de réinitialisation."""
        labels = self.labels
        return (
            '<div class="builder-actions"><button type="button" '
            f'class="primary" data-builder-add>{labels["builder_add"]}'
            '</button><button type="button" data-builder-reset>'
            f"{labels['builder_reset']}</button></div>"
        )

    def builder_form(self):
        """Compose le formulaire du constructeur de graphiques."""
        fields = (
            ("object", "builder_object"),
            ("dimension", "builder_dimension"),
            ("measure", "builder_measure"),
            ("type", "builder_chart"),
            ("filter", "builder_filter"),
        )
        selects = "".join(
            self.builder_select(key, label) for key, label in fields
        )
        return (
            '<form class="builder-form" data-chart-builder>'
            f"{selects}{self.builder_title_field()}"
            f"{self.builder_actions()}</form>"
        )

    def builder(self):
        """Compose la section du constructeur de graphiques."""
        labels = self.labels
        return (
            '<section class="panel builder" id="chart-builder" '
            'aria-labelledby="builder-title"><div class="section-head"><div>'
            f'<h2 id="builder-title">{labels["builder_title"]}</h2>'
            f"<p>{labels['builder_hint']}</p></div></div>"
            f"{self.builder_form()}"
            '<div class="builder-preview" data-builder-preview '
            'aria-live="polite"></div>'
            '<div class="custom-gallery" data-custom-gallery>'
            f"<h3>{labels['builder_gallery']}</h3>"
            '<p class="gallery-status" role="status" '
            "data-gallery-status></p>"
            '<p class="empty" data-gallery-empty>'
            f"{labels['builder_gallery_empty']}</p>"
            '<div class="custom-gallery-grid" data-gallery-grid></div>'
            "</div></section>"
        )

    def trip_lookup(self):
        """Indexe les tournées par leur code."""
        return {t.code: t for t in self.trips}

    def palette_payload(self, p, lookup):
        """Décrit une palette pour les graphiques personnalisés."""
        labels = self.cfg["labels"]
        t = lookup.get(p.truck)
        dash = "—"
        kind = self.cfg["trips"][t.code][0] if t else dash
        control = labels[primary_issue(t, self.cfg)[1]] if t else dash
        return {
            "palette": p.code,
            "camion": t.code if t else labels["missing"],
            "ville": t.city if t else dash,
            "type": kind,
            "quai": t.dock if t else dash,
            "depart": t.time if t else dash,
            "etape": labels[stage(p, t)],
            "chargement": labels["loaded" if p.loaded else "planned"],
            "controle": control,
            "kg": float(p.kg),
            "m3": float(p.m3),
            "rang": p.rank,
            "stop": p.stop,
        }

    def truck_payload(self, t):
        """Décrit une tournée pour les graphiques personnalisés."""
        labels = self.cfg["labels"]
        return {
            "camion": t.code,
            "ville": t.city,
            "type": self.cfg["trips"][t.code][0],
            "quai": t.dock,
            "depart": t.time,
            "controle": labels[primary_issue(t, self.cfg)[1]],
            "priorite": labels[f"priority_{priority(t, self.cfg)}"],
            "kg": float(t.kg),
            "m3": float(t.m3),
            "palettes": len(t.rows),
            "chargees": sum(p.loaded for p in t.rows),
        }

    def dimension(self, key, label_key=None):
        """Décrit une dimension du constructeur avec son libellé."""
        labels = self.cfg["labels"]
        name = label_key or DIMENSION_LABELS[key]
        return {"key": key, "label": labels[name]}

    def measure_spec(self, key, label_key, field, mode):
        """Décrit une mesure du constructeur et son mode de calcul."""
        return {
            "key": key,
            "label": self.cfg["labels"][label_key],
            "field": field,
            "mode": mode,
        }

    def chart_dimensions(self):
        """Décrit les dimensions disponibles pour chaque objet."""
        palette_keys = (
            "camion",
            "ville",
            "etape",
            "chargement",
            "quai",
            "depart",
            "type",
            "controle",
        )
        truck_keys = ("camion", "ville", "type", "quai", "depart", "controle")
        trucks = [self.dimension(k) for k in truck_keys]
        trucks.append(self.dimension("priorite", "priority"))
        return {
            "palettes": [self.dimension(k) for k in palette_keys],
            "camions": trucks,
        }

    def chart_measures(self):
        """Décrit les mesures disponibles pour chaque objet."""
        count = self.measure_spec("count", "measure_count", "", "count")
        kg = self.measure_spec("kg", "measure_kg", "kg", "sum")
        m3 = self.measure_spec("m3", "measure_m3", "m3", "sum")
        palettes = self.measure_spec(
            "palettes", "measure_palettes", "palettes", "sum"
        )
        loaded = self.measure_spec(
            "loaded", "measure_loaded", "chargees", "sum"
        )
        return {
            "palettes": [count, kg, m3],
            "camions": [count, palettes, loaded, kg, m3],
        }

    def chart_labels(self):
        """Assemble les libellés bruts utiles au constructeur JS."""
        labels = self.cfg["labels"]
        objects = [
            ["palettes", labels["builder_object_palettes"]],
            ["camions", labels["builder_object_trucks"]],
        ]
        types = [
            ["bar", labels["chart_bar"]],
            ["hbar", labels["chart_hbar"]],
            ["donut", labels["chart_donut"]],
            ["line", labels["chart_line"]],
        ]
        return {
            "all": labels["builder_all"],
            "autoTitle": labels["builder_auto_title"],
            "empty": labels["builder_empty"],
            "remove": labels["builder_remove"],
            "added": labels["builder_added"],
            "removed": labels["builder_removed"],
            "objects": objects,
            "dimensions": self.chart_dimensions(),
            "measures": self.chart_measures(),
            "chartTypes": types,
        }

    def chart_payload(self):
        """Prépare les données JSON du constructeur de graphiques."""
        lookup = self.trip_lookup()
        return {
            "palettes": [self.palette_payload(p, lookup) for p in self.rows],
            "camions": [self.truck_payload(t) for t in self.trips],
            "labels": self.chart_labels(),
            "filters": {
                "palettes": {"field": "camion"},
                "camions": {"field": "controle"},
            },
        }

    def chart_json(self):
        """Sérialise les données des graphiques sans fermer la balise."""
        text = json.dumps(self.chart_payload(), ensure_ascii=False)
        for char, code in (("<", "u003c"), (">", "u003e"), ("&", "u0026")):
            text = text.replace(char, f"\\{code}")
        return (
            f'<script type="application/json" id="chart-data">{text}</script>'
        )

    def registry_row(self, p, lookup):
        """Décrit une palette dans le registre global."""
        t = lookup.get(p.truck)
        labels = self.labels
        truck = safe(t.code) if t else labels["missing"]
        city = safe(t.city) if t else "—"
        status = (
            self.badge(t)
            if t
            else f'<span class="badge neutral">{labels["missing"]}</span>'
        )
        return (
            f"<tr><td><code>{safe(p.code)}</code></td><td>{truck}</td>"
            f"<td>{city}</td><td>{p.rank or '—'}</td><td>{p.stop}</td>"
            f"<td>{measure(p.kg)} {labels['unit']}</td>"
            f"<td>{measure(p.m3)} {labels['cube']}</td>"
            f"<td>{status}</td></tr>"
        )

    def registry_table(self):
        """Affiche toutes les palettes du lot dans un tableau."""
        labels = self.labels
        head = (
            '<section class="schedule panel registry" '
            'aria-labelledby="registry-title">'
            f'<h2 id="registry-title">{labels["registry_title"]}</h2>'
            f"<p>{labels['registry_hint']}</p>"
        )
        if not self.rows:
            return f'{head}<p class="empty">{labels["empty"]}</p></section>'
        lookup = self.trip_lookup()
        heads = "".join(
            f'<th scope="col">{labels[k]}</th>' for k in REGISTRY_KEYS
        )
        rows = "".join(self.registry_row(p, lookup) for p in self.rows)
        return (
            f"{head}"
            '<div class="table-wrap" tabindex="0" role="region" '
            'aria-labelledby="registry-title">'
            f'<table class="data-table registry-table"><thead><tr>{heads}'
            f"</tr></thead><tbody>{rows}</tbody></table></div></section>"
        )

    def dashboard(self):
        """Lie chaque camion aux jauges, analyses et registres."""
        labels = self.labels
        panels = "".join(self.panel(i, t) for i, t in enumerate(self.trips))
        bars = "".join(self.bar(i, t) for i, t in enumerate(self.trips))
        return (
            '<div class="split"><div class="panel plan-panel" '
            f'id="loading-plan">{panels}</div>'
            f'<section class="panel trips"><h2>{labels["chart"]}</h2>'
            f"<p>{labels['inspect']}</p>{bars}</section></div>"
            f"{self.charts()}{self.builder()}{self.chart_json()}"
            f"{self.control_table()}{self.registry_table()}"
        )

    def flow_card(self, p, t, key):
        """Affiche une palette avec les identifiants utiles à la recherche."""
        truck = safe(p.truck) if t else self.labels["missing"]
        city = safe(t.city) if t else ""
        status = self.badge(t) if t else ""
        return (
            '<article class="card" data-flow-card '
            f'data-truck="{safe(p.truck)}" '
            f'data-stage="{key}" data-search="{safe(p.code)} {truck} {city}">'
            f'<h3>{safe(p.code)}</h3><div class="card-route">'
            f"{truck}{' · ' + city if city else ''}</div>"
            f"{self.palette_facts(p)}{status}</article>"
        )

    def filter_select(self, key, values, all_key):
        """Écrit un filtre à partir des valeurs présentées."""
        labels = self.labels
        options = option("*", labels[all_key])
        options += "".join(option(value, label) for value, label in values)
        return (
            f'<label>{labels[f"{key}_filter"]}<select data-filter="{key}">'
            f"{options}</select></label>"
        )

    def filters(self, stages, count):
        """Produit les filtres locaux et annonce le nombre de résultats."""
        labels = self.labels
        trucks = [(t.code, safe(f"{t.code} · {t.city}")) for t in self.trips]
        trucks.append(("", labels["missing"]))
        truck = self.filter_select("truck", trucks, "all_trucks")
        step = self.filter_select(
            "stage", [(k, labels[k]) for k in stages], "all_stages"
        )
        return (
            '<div class="filter-panel panel">'
            f'<label>{labels["search"]}<input type="search" data-search-input '
            f'placeholder="{labels["search_placeholder"]}"></label>'
            f'{truck}{step}<button type="button" data-filter-reset>'
            f"{labels['reset']}</button></div>"
            f'<div class="result-line" role="status">'
            f'<span class="result-tally">{labels["count"]} · '
            f"<b data-result-count>{count}</b></span>"
            "<span data-no-results hidden>"
            f"{labels['no_results']}</span></div>"
        )

    def flow_column(self, key, cards):
        """Matérialise une étape et son état vide."""
        hidden = " hidden" if cards else ""
        return (
            f'<section class="column panel {key}" data-flow-column>'
            f'<div class="column-heading"><h2>{self.labels[key]}</h2>'
            f"<span data-column-count>{len(cards)}</span></div>"
            + "".join(cards)
            + f'<p class="empty" data-column-empty{hidden}>'
            f"{self.labels['empty']}</p></section>"
        )

    def flow(self, rows):
        """Prépare les cartes par étape et leurs critères de recherche."""
        groups = {k: [] for k in ("waiting", "assigned", "loading", "alert")}
        lookup = {t.code: t for t in self.trips}
        for p in rows:
            t = lookup.get(p.truck)
            key = stage(p, t)
            groups[key].append(self.flow_card(p, t, key))
        columns = "".join(self.flow_column(k, v) for k, v in groups.items())
        filters = self.filters(groups, len(rows))
        return f'{filters}<div class="board">{columns}</div>'

    def overview_stat(self, data, key, label):
        """Écrit un compteur de la synthèse d'exploitation."""
        return (
            '<div class="overview-stat">'
            f'<span class="stat-value">{data[key]}</span>'
            f'<span class="stat-label">{label}</span></div>'
        )

    def overview_strip(self):
        """Affiche les volumes de flotte calculés par le domaine."""
        labels = self.labels
        data = overview(self.rows, self.trips, self.cfg)
        fields = (
            ("palettes", "total_palettes"),
            ("trucks", "total_trucks"),
            ("loaded", "loaded_pallets"),
            ("to_load", "to_load_pallets"),
            ("unassigned", "unassigned_pallets"),
            ("departed", "departed_trucks"),
        )
        stats = "".join(
            self.overview_stat(data, key, labels[label])
            for key, label in fields
        )
        return (
            f'<section class="overview-strip" '
            f'aria-label="{labels["overview_title"]}">'
            '<div class="overview-head"><h2>'
            f"{labels['overview_title']}</h2><p>{labels['overview_hint']}</p>"
            f'</div><div class="overview-stats">{stats}</div></section>'
        )

    def metrics(self):
        """Ajoute des sous-titres aux indicateurs fournis par le moteur."""
        labels = self.labels
        cards = "".join(
            f'<section class="metric panel {k}"><h2>{labels[k]}</h2>'
            f"<strong>{v}</strong><small>{labels[f'{k}_hint']}"
            + (
                f" · {self.cfg['window_min']} {labels['minutes']}"
                if k == "soon"
                else ""
            )
            + "</small></section>"
            for k, v in summary(self.trips, self.cfg).items()
        )
        return cards + self.overview_strip()

    def page_assets(self):
        """Regroupe les ressources incorporées attendues par le modèle."""
        assets = self.assets
        return {
            "logo": assets["logo"],
            "css": assets["style"],
            "css_scene3d": assets["scene_style"],
            "css_charts": assets["charts_style"],
            "js": assets["script"],
            "js_theme": assets["theme_script"],
            "js_scene3d": assets["scene_script"],
            "js_charts": assets["charts_script"],
        }

    def reload_meta(self):
        """Produit le script de rafraîchissement navigateur en veille."""
        if self.reload_seconds:
            seconds = int(self.reload_seconds)
            return (
                f'<meta http-equiv="refresh" content="{seconds}">'
                f"<script>{PERIODIC_RELOAD_JS}</script>"
            )
        if self.live_reload:
            return f"<script>{LIVE_RELOAD_JS}</script>"
        return ""

    def school_logo_uri(self):
        """Encode le logo de l'école pour l'intégrer hors connexion."""
        path = self.base / self.cfg["paths"]["school_logo"]
        data = b64encode(path.read_bytes()).decode("ascii")
        return f"data:image/png;base64,{data}"

    def page_values(self, page, content, stamp):
        """Assemble les valeurs de substitution du modèle de page."""
        paths = self.cfg["paths"]
        current = 'aria-current="page"'
        values = self.page_assets()
        values.update(
            page=page,
            title=self.labels[page],
            intro=self.labels[f"{page}_intro"],
            content=content,
            metrics=self.metrics(),
            stamp=safe(stamp),
            source_file=safe(paths["input"]),
            dashboard_url=quote(paths["dashboard"], safe=""),
            flow_url=quote(paths["flow"], safe=""),
            dashboard_current=current if page == "dashboard" else "",
            flow_current=current if page == "flow" else "",
            clock=safe(self.cfg["clock"]),
            reload_meta=self.reload_meta(),
            school_logo=self.school_logo_uri(),
        )
        return values

    def page(self, page, content, stamp):
        """Inclut navigation, provenance, date et indicateurs calculés."""
        values = self.page_values(page, content, stamp)
        return Template(self.assets["layout"]).substitute(
            {**self.labels, **values}
        )
