#!/usr/bin/env python3
"""Genera una única foto de cifras públicas a partir de los datos del build."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def build(events_path: Path, source_status_path: Path | None, version: str, release: str) -> dict:
    payload = json.loads(events_path.read_text(encoding="utf-8"))
    events = payload.get("events", [])
    sources = {
        source.get("url")
        for event in events
        for source in (event.get("sources") or [])
        if source.get("url")
    }
    primary_sources = []
    primary_documents = 0
    if source_status_path and source_status_path.exists():
        status = json.loads(source_status_path.read_text(encoding="utf-8"))
        primary_sources = [
            {"id": row.get("id"), "name": row.get("name"), "ok": row.get("ok"), "count": row.get("count")}
            for row in status.get("sources", [])
        ]
        primary_documents = sum(int(row.get("count") or 0) for row in status.get("sources", []))
    return {
        "generated_at": payload.get("generated_at"),
        "version": version,
        "release": release,
        "events": {
            "total": len(events),
            "confirmed": sum(1 for e in events if e.get("verification_status") == "CONFIRMADO"),
            "documented": sum(1 for e in events if e.get("verification_status") == "DOCUMENTADO"),
            "pending": sum(1 for e in events if e.get("verification_status") == "PENDIENTE"),
            "categories": len({e.get("category") for e in events if e.get("category")}),
            "source_links": len(sources),
            "coordinates": sum(1 for e in events if e.get("lat") is not None and e.get("lon") is not None),
            "unlocated": sum(1 for e in events if e.get("lat") is None or e.get("lon") is None),
        },
        "primary": {"sources": len(primary_sources), "documents": primary_documents, "rows": primary_sources},
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--events", type=Path, required=True)
    parser.add_argument("--source-status", type=Path)
    parser.add_argument("--version", default="0.1.1")
    parser.add_argument("--release", default="")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    facts = build(args.events, args.source_status, args.version, args.release)
    args.out.write_text(json.dumps(facts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(facts["events"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
