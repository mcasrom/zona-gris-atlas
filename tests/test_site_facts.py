import json
from pathlib import Path

from scripts.build_site_facts import build


def test_site_facts_counts(tmp_path: Path) -> None:
    events = tmp_path / "events.json"
    events.write_text(json.dumps({
        "generated_at": "2026-11-29T00:00:00+00:00",
        "events": [
            {"verification_status": "DOCUMENTADO", "category": "gnss", "lat": 1, "lon": 2, "sources": [{"url": "https://a"}, {"url": "https://b"}]},
            {"verification_status": "PENDIENTE", "category": "ciberataque", "sources": [{"url": "https://a"}]},
        ],
    }), encoding="utf-8")
    facts = build(events, None, "0.1.1", "test")
    assert facts["events"] == {
        "total": 2, "confirmed": 0, "documented": 1, "pending": 1,
        "categories": 2, "source_links": 2, "coordinates": 1, "unlocated": 1,
    }
    assert facts["primary"] == {"sources": 0, "documents": 0, "rows": []}
