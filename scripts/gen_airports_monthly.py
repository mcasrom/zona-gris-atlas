#!/usr/bin/env python3
"""Genera archivo mensual de aeropuertos desde data/baseline/airports.csv.

Salida: web/aeropuertos/<YYYY-MM>.html + web/aeropuertos/index.html.
No calcula tendencia ni atribución; solo lista los eventos aceptados por mes.
"""
from __future__ import annotations

import csv
import html
import json
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "baseline" / "airports.csv"
OUT = ROOT / "web" / "aeropuertos"
BASE = "https://zonagris.pruebapublica.com"
VERSION = "v0.1.2"
REVIEW = "04/12/2026"

def esc(x):
    return html.escape(str(x or ""))


def fmt_date(x):
    try:
        return date.fromisoformat(x).strftime("%d/%m/%Y")
    except ValueError:
        return esc(x)


def page(title, desc, body, canonical, nav=""):
    return f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · Atlas Zona Gris</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canonical)}"><meta name="robots" content="index,follow">
<meta property="og:type" content="website"><meta property="og:title" content="{esc(title)} · Atlas Zona Gris"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{esc(canonical)}"><meta property="og:image" content="https://zonagris.pruebapublica.com/assets/img/og-aeropuertos.png"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)} · Atlas Zona Gris"><meta name="twitter:description" content="{esc(desc)}"><meta name="twitter:image" content="https://zonagris.pruebapublica.com/assets/img/og-aeropuertos.png">
<link rel="stylesheet" href="../assets/css/styles.css"><style>
.wrap{{max-width:980px;margin:0 auto;padding:24px}} .lead{{color:#475569}} .note{{font-size:.86rem;color:#64748b}} table{{width:100%;border-collapse:collapse;font-size:.86rem}} th,td{{text-align:left;padding:8px;border-bottom:1px solid #e2e8f0;vertical-align:top}} th{{background:#f8fafc;color:#64748b;text-transform:uppercase;letter-spacing:.04em}} .st{{white-space:nowrap;font-weight:700}} .tag{{display:inline-block;padding:1px 6px;border-radius:99px;background:#f1f5f9;font-size:.75rem}} .top{{padding:18px 0;border-bottom:1px solid #e2e8f0;margin-bottom:18px}} .top a{{color:#0b5cad;text-decoration:none;margin-right:12px}} .foot{{margin-top:30px;padding-top:14px;border-top:1px solid #e2e8f0;color:#64748b;font-size:.8rem}}
</style></head><body><div class="wrap"><div class="top"><a href="../index.html">Zona Gris</a><a href="../baseline-aeropuertos.html">Baseline</a><a href="../aeropuertos/index.html">Archivo mensual</a>{nav}</div><p class="note">Datos: baseline v1.8 · 05-dic-2026 · página: 04-dic-2026 · software {VERSION}</p>{body}<div class="foot">Miguel Castillo · software {VERSION} · revisión {REVIEW} · datos: baseline v1.8</div></div></body></html>'''

rows = list(csv.DictReader(SRC.open(encoding="utf-8", newline="")))
baseline = json.loads((ROOT / "data" / "baseline" / "airports-baseline.json").read_text(encoding="utf-8"))
complete_n = baseline["n_events"]
partial_n = baseline["n_partial"]
partial_months = set(baseline.get("partial_months", {}))
by = defaultdict(list)
for r in rows:
    by[r.get("event_date", "")[:7]].append(r)
for m in by:
    by[m].sort(key=lambda r: r.get("event_date", ""), reverse=True)
months = [f"{y}-{m:02d}" for y,m in [(2024,11),(2024,12)] + [(2025,m) for m in range(1,13)] + [(2026,m) for m in range(1,12)]]
OUT.mkdir(parents=True, exist_ok=True)
# index archive
cards = "".join(f'<tr><td><a href="{m}.html">{m}</a></td><td>{len(by.get(m, []))}</td><td>{("parcial · fuera de la base" if m in partial_months else str(sum(1 for r in by.get(m, []) if r.get("status")=="CORROBORADO")) + " corroborados")}</td></tr>' for m in reversed(months))
body = f'<h1>Archivo mensual de aeropuertos</h1><p class="lead">{complete_n} eventos en 24 meses completos + {partial_n} parciales de 2026-11. No es un censo ni una tendencia.</p><table><thead><tr><th>Mes</th><th>Eventos</th><th>Estado</th></tr></thead><tbody>{cards}</tbody></table><p class="note">Fuente: <code>data/baseline/airports.csv</code>. Un evento por episodio; los seguimientos no cuentan como eventos nuevos.</p>'
(OUT/"index.html").write_text(page("Archivo mensual de aeropuertos", "Archivo mensual de eventos aeroportuarios del baseline N1.", body, f"{BASE}/aeropuertos/"), encoding="utf-8")
# monthly pages
for m in months:
    trs = "".join(
        f'<tr><td>{fmt_date(r.get("event_date"))}</td><td><strong>{esc(r.get("airport"))}</strong></td><td>{esc(r.get("country") or "—")}</td><td>{esc(r.get("event_type"))}</td><td class="st">{esc(r.get("status"))}</td><td><a href="{esc(r.get("source_url"))}" target="_blank" rel="noopener">Fuente ↗</a></td></tr>'
        for r in by.get(m, [])
    )
    if not trs:
        trs = '<tr><td colspan="6">Sin eventos aceptados en este mes.</td></tr>'
    doc = f'<p class="note"><a href="index.html">← Archivo mensual</a> · <a href="../baseline-aeropuertos.html">Baseline</a></p><h1>{m}: {len(by.get(m, []))} eventos aeroportuarios</h1><p class="lead">{"Mes parcial: se muestra aparte y no entra en la mediana ni en el IQR." if m in partial_months else "Eventos aceptados en el baseline N1. La fecha es la del hecho, no la de publicación."} No se atribuye autoría ni campaña.</p><p class="note">{sum(1 for r in by.get(m, []) if r.get("status")=="CORROBORADO")} corroborados · {len(by.get(m, []))} registros en la muestra.</p><table><thead><tr><th>Fecha</th><th>Aeropuerto</th><th>País</th><th>Tipo</th><th>Estado</th><th>Fuente</th></tr></thead><tbody>{trs}</tbody></table>'
    (OUT/f"{m}.html").write_text(page(f"Aeropuertos · {m}", f"{len(by[m])} eventos aeroportuarios documentados en {m}.", doc, f"{BASE}/aeropuertos/{m}.html"), encoding="utf-8")
print(f"monthly: {len(months)} meses · {len(rows)} eventos · {OUT}")
