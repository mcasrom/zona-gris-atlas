#!/usr/bin/env python3
"""Comprueba que portada, events.json y site_facts.json cuentan lo mismo."""
import json
import re
import sys
from pathlib import Path


def main() -> int:
    web = Path(sys.argv[1] if len(sys.argv) > 1 else "web")
    html = (web / "index.html").read_text(encoding="utf-8")
    m = re.search(r'data-stat="total">(\d+)<', html)
    if not m:
        print("check_web_counts: no encuentro data-stat=total en index.html", file=sys.stderr)
        return 1
    html_total = int(m.group(1))
    events = json.loads((web / "assets/data/events.json").read_text(encoding="utf-8"))
    events_total = int(events.get("count", len(events.get("events", []))))
    facts_path = web / "assets/data/site_facts.json"
    if not facts_path.exists():
        print("check_web_counts: falta site_facts.json", file=sys.stderr)
        return 1
    facts = json.loads(facts_path.read_text(encoding="utf-8"))
    facts_total = int(facts["events"]["total"])
    if len({html_total, events_total, facts_total}) != 1:
        print(
            f"check_web_counts: desfase portada={html_total} events={events_total} site_facts={facts_total}",
            file=sys.stderr,
        )
        return 1
    print(f"check_web_counts: ok ({html_total})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
