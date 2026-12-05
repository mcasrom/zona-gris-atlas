#!/usr/bin/env python3
"""Incrusta una tabla estática de incidentes para lectores sin JavaScript."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
PAGE = WEB / "incidentes.html"
DATA = WEB / "assets" / "data" / "incidentes.json"


def esc(value) -> str:
    return html.escape(str(value or ""))


def build_table(events: list[dict]) -> str:
    rows = []
    for event in events:
        sources = event.get("sources") or []
        source = sources[0].get("url") if sources else ""
        source_html = f'<a href="{esc(source)}" rel="noopener" target="_blank">Fuente ↗</a>' if source else "—"
        attribution = event.get("attribution") or {}
        status = attribution.get("status") or "none"
        status_label = {"official": "Oficial", "claimed": "Reivindicada", "none": "Por definir"}.get(status, status)
        rows.append(
            "<tr>"
            f"<td>{esc(event.get('id'))}</td>"
            f"<td>{esc(event.get('event_date'))}</td>"
            f"<td><strong>{esc(event.get('title'))}</strong><br><span class=\"muted small\">{esc((event.get('description') or '')[:180])}</span></td>"
            f"<td>{esc(event.get('category_label') or event.get('category'))}</td>"
            f"<td>{esc(event.get('place') or 'No documentado')}</td>"
            f"<td>{esc(event.get('verification_status') or 'PENDIENTE')}</td>"
            f"<td>{esc(status_label)}</td>"
            f"<td>{source_html}</td>"
            "</tr>"
        )
    return (
        '<div class="table-wrap"><table class="incident-table"><caption class="muted small">'
        f"Tabla estática de {len(rows)} registros publicados. No es un censo ni una confirmación de autoría."
        '</caption><thead><tr><th>ID</th><th>Fecha</th><th>Hecho</th><th>Dominio</th><th>Zona</th><th>Verificación</th><th>Atribución</th><th>Fuente</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>'
    )


def main() -> int:
    if not PAGE.exists() or not DATA.exists():
        print("faltan incidentes.html o incidentes.json")
        return 1
    payload = json.loads(DATA.read_text(encoding="utf-8"))
    events = payload.get("events", [])
    table = build_table(events)
    block = (
        "<!-- STATIC_INCIDENTS_START -->\n"
        "<noscript>\n"
        "<style>#incident-rows,.incident-toolbar,.incident-pager{display:none}</style>\n"
        '<p class="notice">La tabla interactiva necesita JavaScript. Esta es la tabla estática de la misma captura; también puedes descargar los registros en <a href="/api/atlas/incidentes.csv">CSV</a>.</p>\n'
        f"{table}\n"
        "</noscript>\n"
        "<!-- STATIC_INCIDENTS_END -->"
    )
    text = PAGE.read_text(encoding="utf-8")
    updated, count = re.subn(r"<!-- STATIC_INCIDENTS_START -->.*?<!-- STATIC_INCIDENTS_END -->", block, text, flags=re.S, count=1)
    if count != 1:
        print("no encuentro los marcadores STATIC_INCIDENTS")
        return 1
    PAGE.write_text(updated, encoding="utf-8")
    print(f"fallback estático: {len(events)} registros")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
