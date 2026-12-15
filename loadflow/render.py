"""Composition des instantanés HTML avec ressources incorporées."""

from html import escape
from string import Template
from urllib.parse import quote

from .domain import action, percent, priority, remaining, stage, summary


def safe(value):
    """Échappe les textes provenant du CSV ou de la configuration."""
    return escape(str(value))


def measure(value):
    """Présente les mesures avec la virgule décimale et les milliers."""
    grouped = f"{value:,f}".replace(",", " ")
    return grouped.replace(".", ",").replace("-", "−")


def option(value, label):
    """Produit une option dont le texte est déjà échappé."""
    return f'<option value="{safe(value)}">{label}</option>'


class Renderer:
    def __init__(self, base, cfg, trips):
        """Charge les ressources locales une seule fois."""
        self.cfg = cfg
        self.labels = {k: safe(v) for k, v in cfg["labels"].items()}
        self.trips = trips
        paths = cfg["paths"]
        self.assets = {
            k: (base / paths[k]).read_text(encoding="utf-8")
            for k in ("layout", "style", "script", "logo", "truck")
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

    def scene_slot(self, i, n, p):
        """Positionne une palette ou une place du schéma isométrique."""
        x = 50 + (3 - n // 3) * 79 + n % 3 * 35
        y = 189 - (3 - n // 3) * 23 + n % 3 * 19
        label = self.labels["free"]
        state, shape, palette = "free", "slot", ' aria-hidden="true"'
        stripe = ""
        if p:
            state, shape = self.palette_state(p), "box"
            label = f"{safe(p.code)} · {self.labels[state]}"
            palette = (
                f' data-scene-palette="{n}" role="button" tabindex="0"'
                f' aria-label="{label}" aria-controls="details-{i}"'
                f' aria-pressed="{str(n == 0).lower()}"'
            )
            if state == "planned":
                stripe = f'<use href="#stripe{i}" x="{x}" y="{y}"/>'
        return (
            f'<g class="{state}"{palette}><title>{label}</title>'
            f'<use href="#{shape}{i}" x="{x}" y="{y}"/>{stripe}</g>'
        )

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

    def views(self, i, t):
        """Laisse la vue de dessus accessible au-delà de douze palettes."""
        labels = self.labels
        if len(t.rows) > 12:
            return f'<div data-view-panel="plan">{self.plan(i, t)}</div>'
        return (
            f'<div class="views" role="group" aria-label="{labels["views"]}">'
            f'<button type="button" data-view="iso" aria-pressed="true" '
            f'aria-controls="iso-{i}">'
            f"{labels['isometric']}</button>"
            f'<button type="button" data-view="plan" aria-pressed="false" '
            f'aria-controls="plan-{i}">'
            f"{labels['top_view']}</button></div>"
            f'<div data-view-panel="iso" id="iso-{i}">{self.scene(i, t)}</div>'
            f'<div data-view-panel="plan" id="plan-{i}" hidden>'
            f"{self.plan(i, t)}</div>"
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
            '<div class="table-wrap" tabindex="0" aria-labelledby="controls">'
            f"<table><thead><tr>{heads}</tr></thead>"
            f"<tbody>{rows}</tbody></table></div></section>"
        )

    def dashboard(self):
        """Lie chaque camion aux jauges et au plan détaillé."""
        labels = self.labels
        panels = "".join(self.panel(i, t) for i, t in enumerate(self.trips))
        bars = "".join(self.bar(i, t) for i, t in enumerate(self.trips))
        return (
            '<div class="split"><div class="panel plan-panel" '
            f'id="loading-plan">{panels}</div>'
            f'<section class="panel trips"><h2>{labels["chart"]}</h2>'
            f"<p>{labels['inspect']}</p>{bars}</section></div>"
            f"{self.control_table()}"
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

    def metrics(self):
        """Ajoute des sous-titres aux indicateurs fournis par le moteur."""
        labels = self.labels
        return "".join(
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

    def page(self, page, content, stamp):
        """Inclut navigation, provenance, date et indicateurs calculés."""
        paths = self.cfg["paths"]
        current = 'aria-current="page"'
        return Template(self.assets["layout"]).substitute(
            self.labels,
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
            logo=self.assets["logo"],
            css=self.assets["style"],
            js=self.assets["script"],
        )
