#!/usr/bin/env python3
"""Genera relaciones descriptivas explícitas; no infiere coordinación."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

TYPES = {"coincidencia_temporal", "coincidencia_funcional", "documental"}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--events", type=Path, required=True)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    payload = json.loads(args.events.read_text(encoding="utf-8"))
    events = payload.get("events", [])
    by_id = {event.get("id"): event for event in events}
    config = json.loads(args.config.read_text(encoding="utf-8"))
    groups = []
    for raw in config.get("groups", []):
        rel_type = raw.get("type")
        if rel_type not in TYPES:
            raise ValueError(f"tipo de relación no permitido: {rel_type}")
        ids = [event_id for event_id in raw.get("event_ids", []) if event_id in by_id]
        if len(ids) < 2:
            continue
        groups.append({
            "id": raw.get("id"),
            "type": rel_type,
            "label": raw.get("label"),
            "note": raw.get("note"),
            "events": [
                {
                    "id": event_id,
                    "title": by_id[event_id].get("title"),
                    "date": by_id[event_id].get("event_date"),
                    "status": by_id[event_id].get("verification_status"),
                }
                for event_id in ids
            ],
        })
    payload = {
        "generated_at": payload.get("generated_at"),
        "groups": groups,
        "counts": {
            "groups": len(groups),
            "events": sum(len(group["events"]) for group in groups),
            "documental": sum(1 for group in groups if group["type"] == "documental"),
        },
        "limits": "Relaciones descriptivas: no implican coordinación, autoría ni intención. La coordinación acreditada requeriría evidencia independiente.",
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("relaciones", payload["counts"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
