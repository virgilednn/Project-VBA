"""Composition des instantanés HTML avec ressources incorporées."""

from html import escape
from string import Template

from .domain import percent, stage, summary


def safe(value):
    """Échappe les textes provenant du CSV ou de la configuration."""
    return escape(str(value))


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
        """Affiche tous les contrôles avec texte et couleur."""
        tone = "bad" if t.issues else "good"
        names = [self.labels[k] for k in t.issues or ["ok"]]
        return f'<span class="{tone}">{" · ".join(names)}</span>'

    def scene(self, i, t):
        """Dessine un schéma de douze places, du fond vers la porte."""
        boxes = []
        for n in range(12):
            x = 50 + (3 - n // 3) * 79 + n % 3 * 35
            y = 189 - (3 - n // 3) * 23 + n % 3 * 19
            label, state = self.labels["free"], "free"
            if n < len(t.rows):
                p = t.rows[n]
                state = "loaded" if p.loaded else "planned"
                label = self.labels[state] + " · " + self.details(p)
            shape = "slot" if state == "free" else "box"
            boxes.append(
                f'<g class="{state}"><title>{label}</title>'
                f'<use href="#{shape}{i}" x="{x}" y="{y}"/></g>'
            )
        return Template(self.assets["truck"]).substitute(
            i=i, boxes="".join(boxes), preview=self.labels["preview"]
        )

    def panel(self, i, t):
        """Relie chaque schéma au départ sélectionné."""
        labels = self.labels
        legend = "".join(
            f'<span class="{k}">● {labels[k]}</span>'
            for k in ("loaded", "planned", "free")
        )
        scene = (
            self.scene(i, t)
            if len(t.rows) <= 12
            else "".join(f"<p>{self.details(p)}</p>" for p in t.rows)
        )
        hide = "hidden" if i else ""
        return (
            f'<article data-trip="{i}" {hide}><div class="line">'
            f"<h2>{labels['preview']}</h2><code>{safe(t.code)}</code></div>"
            f'{scene}<div class="line legend">{legend}</div>'
            f'<div class="line totals"><b>{t.kg} {labels["unit"]}</b>'
            f"<b>{str(t.m3).replace('.', ',')} {labels['cube']}</b>"
            f"<b>{len(t.rows)} {labels['count']}</b></div></article>"
        )

    def bar(self, i, t):
        """Produit un sélecteur accessible et deux jauges distinctes."""
        gauges = ""
        for key, value in (("weight", t.weight), ("volume", t.volume)):
            gauges += (
                f'<span class="gauge {key}">{self.labels[key]}'
                f'<i><em style="width:{min(value, 1):.2%}"></em></i>'
                f"{percent(value)}</span>"
            )
        return (
            f'<button data-trip="{i}" aria-pressed="{str(i == 0).lower()}">'
            f'<span class="line"><b>{safe(t.code)} · {safe(t.city)}</b>'
            f"{self.badge(t)}</span>{gauges}</button>"
        )

    def headings(self):
        """Traduit les en-têtes dans l'ordre des cellules."""
        keys = ("departure", "truck", "destination", "dock", "count", "status")
        return "".join(f"<th>{self.labels[k]}</th>" for k in keys)

    def dashboard(self):
        """Expose le planning chronologique et les anomalies à traiter."""
        labels = self.labels
        panels = bars = rows = ""
        for i, t in enumerate(self.trips):
            panels += self.panel(i, t)
            bars += self.bar(i, t)
            values = [
                safe(t.time),
                safe(t.code),
                safe(t.city),
                safe(t.dock),
                str(len(t.rows)),
                self.badge(t),
            ]
            rows += "<tr>" + "".join(f"<td>{v}</td>" for v in values) + "</tr>"
        heads = self.headings()
        return (
            f'<div class="split"><section>{panels}</section>'
            f"<section><h2>{labels['chart']}</h2><small>{labels['inspect']}</small>"
            f'{bars}</section></div><section class="schedule">'
            f"<h2>{labels['next']}</h2><table><thead><tr>{heads}</tr></thead>"
            f"<tbody>{rows}</tbody></table></section>"
        )

    def details(self, p):
        """Décrit la palette pour le flux et les infobulles."""
        labels = self.labels
        return (
            f"{safe(p.code)} · {p.kg} {labels['unit']} · "
            f"{labels['rank']} {p.rank or '—'} · {labels['stop']} {p.stop}"
        )

    def flow(self, rows):
        """Classe les cartes par état fourni par le moteur."""
        empty = self.labels["empty"]
        groups = dict.fromkeys(("waiting", "assigned", "loading", "alert"), "")
        lookup = {t.code: t for t in self.trips}
        for p in rows:
            t = lookup.get(p.truck)
            key = stage(p, t)
            status = self.badge(t) if t else self.labels["missing"]
            groups[key] += (
                f'<div class="card"><code>{safe(p.truck)}</code>'
                f"<p>{self.details(p)}</p>{status}</div>"
            )
        return (
            '<div class="board">'
            + "".join(
                f"<section><h2>{self.labels[k]}</h2>{v or empty}</section>"
                for k, v in groups.items()
            )
            + "</div>"
        )

    def page(self, page, content, stamp):
        """Inclut navigation, provenance, date et indicateurs calculés."""
        paths = self.cfg["paths"]
        metrics = summary(self.trips, self.cfg)
        cards = "".join(
            f"<section><small>{self.labels[k]}</small>"
            f"<strong>{v}</strong></section>"
            for k, v in metrics.items()
        )
        return Template(self.assets["layout"]).substitute(
            self.labels,
            page=page,
            title=self.labels[page],
            content=content,
            metrics=cards,
            stamp=stamp,
            source_file=safe(paths["input"]),
            dashboard_url=safe(paths["dashboard"]),
            flow_url=safe(paths["flow"]),
            clock=safe(self.cfg["clock"]),
            logo=self.assets["logo"],
            css=self.assets["style"],
            js=self.assets["script"],
        )
