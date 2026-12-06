#!/usr/bin/env python3
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

import yaml
from build_events_data import merge
from build_site_facts import build as build_facts

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
SITE = yaml.safe_load((ROOT / "config" / "site.yaml").read_text(encoding="utf-8"))
REGISTROS = WEB / "assets" / "data" / "registros.json"
EVENTS = ROOT / "data" / "events" / "2026-11-06" / "events.jsonl"
EVENTS_AUTO = ROOT / "data" / "events" / "auto" / "events.jsonl"
EVENTS_WEB = WEB / "assets" / "data" / "events.json"
PRIMARY = ROOT / "data" / "events" / "primary" / "documents.json"
PRIMARY_WEB = WEB / "assets" / "data" / "primary.json"
SOURCE_STATUS = WEB / "assets" / "data" / "source_status.json"
RELATIONS = WEB / "assets" / "data" / "relations.json"
RELATIONS_CONFIG = ROOT / "data" / "event_relations.json"
SITE_FACTS = WEB / "assets" / "data" / "site_facts.json"
PUBLIC_INCIDENTS = ROOT / "data" / "quality" / "reviewed" / "public_incidentes.json"
PUBLIC_INCIDENTS_WEB = WEB / "assets" / "data" / "incidentes.json"
QUERIES_CONFIG = ROOT / "config" / "queries.json"
COVERAGE_WEB = WEB / "assets" / "data" / "coverage.json"
REPO = SITE["repo"].rstrip("/")
SITE_URL = SITE["url"].rstrip("/")


def kofi_button() -> str:
    if not SITE.get("kofi"):
        return ""
    return f'<a class="kofi-link" href="{escape(SITE["kofi"])}">Apoyar en Ko-fi</a>'


def website_jsonld() -> str:
    return json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": SITE["name"],
            "url": SITE_URL + "/",
            "description": SITE["description"],
            "inLanguage": "es",
        },
        ensure_ascii=False,
    )


def _jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_public_incidents() -> None:
    if PUBLIC_INCIDENTS.exists():
        PUBLIC_INCIDENTS_WEB.write_text(PUBLIC_INCIDENTS.read_text(encoding="utf-8"), encoding="utf-8")


def write_events() -> None:
    # Los curados tienen prioridad. Los automáticos se incorporan después y
    # solo si no repiten una URL ni un titular ya presente.
    curated = _jsonl(EVENTS)
    automatic = _jsonl(EVENTS_AUTO)
    assert curated
    rows = merge(curated, automatic)
    generated_at = max((row.get("captured_at") or "" for row in rows), default="")
    payload = {
        "generated_at": generated_at or "2026-11-06T16:00:00Z",
        "count": len(rows),
        "events": rows,
    }
    EVENTS_WEB.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_index_stats() -> None:
    if not EVENTS_WEB.exists():
        return
    events = json.loads(EVENTS_WEB.read_text(encoding="utf-8")).get("events", [])
    if not events:
        return
    counts = {
        "total": len(events),
        "confirmed": sum(1 for e in events if e.get("verification_status") == "CONFIRMADO"),
        "documented": sum(1 for e in events if e.get("verification_status") == "DOCUMENTADO"),
        "pending": sum(1 for e in events if e.get("verification_status") == "PENDIENTE"),
        "coordinates": sum(1 for e in events if e.get("lat") is not None and e.get("lon") is not None),
        "unlocated": sum(1 for e in events if e.get("lat") is None or e.get("lon") is None),
        "sources": len({s.get("url") for e in events for s in e.get("sources", []) if s.get("url")}),
        "categories": len({e.get("category") for e in events if e.get("category")}),
    }
    page = WEB / "index.html"
    text = page.read_text(encoding="utf-8")
    for key, value in counts.items():
        text = re.sub(rf'data-stat="{key}">\d+', f'data-stat="{key}">{value}', text)
    captured = json.loads(EVENTS_WEB.read_text(encoding="utf-8")).get("generated_at")
    if captured:
        from datetime import datetime
        from zoneinfo import ZoneInfo
        try:
            stamp = datetime.fromisoformat(captured.replace("Z", "+00:00")).astimezone(ZoneInfo("Europe/Madrid"))
            months = ("ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic")
            label = f"{stamp.day} {months[stamp.month - 1]} {stamp.year}, {stamp:%H:%M}"
            text = re.sub(r'(<time[^>]*data-last-capture[^>]*>)[^<]*(</time>)', rf'\g<1>{label}\g<2>', text)
            text = text.replace('data-last-capture>', f'data-last-capture datetime="{captured}">', 1)
        except ValueError:
            pass
    page.write_text(text, encoding="utf-8")


def write_primary() -> None:
    if PRIMARY.exists():
        payload = json.loads(PRIMARY.read_text(encoding="utf-8"))
    else:
        payload = {"count": 0, "documents": [], "source": "CERT-EU", "license": "CC BY 4.0"}
    PRIMARY_WEB.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_site_facts() -> None:
    facts = build_facts(EVENTS_WEB, SOURCE_STATUS, str(SITE.get("version", "0.0.0")), "local")
    SITE_FACTS.write_text(json.dumps(facts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_coverage() -> None:
    config = json.loads(QUERIES_CONFIG.read_text(encoding="utf-8"))
    events = json.loads(EVENTS_WEB.read_text(encoding="utf-8")).get("events", []) if EVENTS_WEB.exists() else []
    scope_counts = {}
    located_counts = {}
    for event in events:
        scope = event.get("query_scope")
        if scope:
            scope_counts[scope] = scope_counts.get(scope, 0) + 1
            if event.get("country") or event.get("city") or (event.get("place") and event.get("place") != "No documentado"):
                located_counts[scope] = located_counts.get(scope, 0) + 1
    for region in config.get("regions", []):
        region["scope_events"] = scope_counts.get(region["id"], 0)
        region["located_events"] = located_counts.get(region["id"], 0)
        region["events"] = region["located_events"]
        region["queries_count"] = len(region.get("queries", []))
    COVERAGE_WEB.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_feed() -> None:
    docs = []
    if REGISTROS.exists():
        docs = json.loads(REGISTROS.read_text(encoding="utf-8")).get("documents", [])
        # La promoción militar es un documento B13, no una noticia del Atlas.
        # Se excluye de la superficie pública de novedades, sin tocar B13/B14.
        docs = [doc for doc in docs if not any(term in doc.get("title", "") for term in ("promoción al empleo de General", "Adenda del Mando de Apoyo Logístico"))]
    updated = datetime.now(timezone.utc).isoformat()
    lines = [
        '<?xml version="1.0" encoding="utf-8"?>',
        '<feed xmlns="http://www.w3.org/2005/Atom">',
        f"  <title>{escape(SITE['title'])}</title>",
        f'  <link href="{SITE_URL}/"/>',
        f"  <updated>{updated}</updated>",
        f"  <id>{SITE_URL}/feed.xml</id>",
        "  <author><name>Miguel</name></author>",
    ]
    for doc in docs:
        url = escape(doc["url"])
        lines.extend(
            [
                "  <entry>",
                f"    <title>{escape(doc['title'])}</title>",
                f"    <id>{url}</id>",
                f'    <link href="{url}"/>',
                f"    <updated>{escape(doc['published_at'])}</updated>",
                f"    <summary>{escape(doc['summary'])}</summary>",
                "    <source>",
                f"      <title>{escape(doc['source'])}</title>",
                f'      <link href="{url}"/>',
                "    </source>",
                "  </entry>",
            ]
        )
    lines.append("</feed>")
    (WEB / "feed.xml").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_sitemap() -> None:
    """Genera el sitemap desde las páginas públicas reales.

    Incluye archivos mensuales y de aeropuertos, excluye noindex y 404, y usa
    el mtime de cada página como lastmod. No mantener una lista fija: se
    desincroniza en cuanto se añade una página o un archivo mensual.
    """
    skip = {"404.html", "revision.html", "noviembre-2026.html", "index.html"}
    pages: dict[str, str] = {}
    for path in WEB.rglob("*.html"):
        rel = path.relative_to(WEB).as_posix()
        if rel in skip:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if re.search(r'<meta[^>]+name=["\']robots["\'][^>]+noindex', text, re.I):
            continue
        if rel.endswith("/index.html"):
            # /aeropuertos/index.html -> /aeropuertos/
            # /mes/index.html conserva su canonical actual
            page = rel if rel == "mes/index.html" else rel[: -len("index.html")]
        else:
            page = rel
        pages[page] = datetime.fromtimestamp(path.stat().st_mtime, tz=timezone.utc).date().isoformat()

    root_mtime = datetime.fromtimestamp((WEB / "index.html").stat().st_mtime, tz=timezone.utc).date().isoformat()
    rows = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        f"  <url><loc>{SITE_URL}/</loc><lastmod>{root_mtime}</lastmod></url>",
    ]
    for page, lastmod in sorted(pages.items()):
        rows.append(f"  <url><loc>{SITE_URL}/{page}</loc><lastmod>{lastmod}</lastmod></url>")
    rows.append("</urlset>")
    (WEB / "sitemap.xml").write_text("\n".join(rows) + "\n", encoding="utf-8")
    (WEB / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8"
    )


def write_manifest() -> None:
    payload = {
        "name": SITE["title"],
        "short_name": SITE["name"],
        "description": SITE["description"],
        "lang": "es",
        "id": "/",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "background_color": "#12171D",
        "theme_color": "#12171D",
        "icons": [
            {"src": "/assets/img/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
            {"src": "/assets/img/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
        ],
    }
    (WEB / "site.webmanifest").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def replace_tokens() -> None:
    replacements = {
        "{{SITE_URL}}": SITE_URL,
        "{{SITE_NAME}}": SITE["name"],
        "{{SITE_TITLE}}": SITE["title"],
        "{{SITE_DESC}}": SITE["description"],
        "{{AUTHOR}}": SITE["author"],
        "{{REPO}}": REPO,
        "{{KOFI_BUTTON}}": kofi_button(),
        "{{WEBSITE_JSONLD}}": website_jsonld(),
        "{{YEAR}}": str(datetime.now(timezone.utc).year),
        "{{VERSION}}": str(SITE.get("version", "0.0.0")),
    }
    for path in WEB.rglob("*"):
        if path.suffix not in {".html", ".js", ".xml", ".txt", ".webmanifest"} or not path.is_file():
            continue
        if path.parent.name == "data":
            continue
        text = path.read_text(encoding="utf-8")
        updated = text
        for token, value in replacements.items():
            updated = updated.replace(token, value)
        if updated != text:
            path.write_text(updated, encoding="utf-8")


def main() -> int:
    write_events()
    write_public_incidents()
    write_index_stats()
    write_site_facts()
    import subprocess
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_relations.py"), "--events", str(EVENTS_WEB), "--config", str(RELATIONS_CONFIG), "--out", str(RELATIONS)], check=True)
    write_coverage()
    write_primary()
    write_feed()
    write_sitemap()
    write_manifest()
    replace_tokens()
    print("web ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
