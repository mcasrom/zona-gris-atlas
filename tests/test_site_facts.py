import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_site_facts", ROOT / "scripts" / "build_site_facts.py")
build_site_facts = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(build_site_facts)


def test_site_facts_counts(tmp_path: Path) -> None:
    events = tmp_path / "events.json"
    events.write_text(json.dumps({
        "generated_at": "2026-11-29T00:00:00+00:00",
        "events": [
            {"verification_status": "DOCUMENTADO", "category": "gnss", "lat": 1, "lon": 2, "sources": [{"url": "https://a"}, {"url": "https://b"}]},
            {"verification_status": "PENDIENTE", "category": "ciberataque", "sources": [{"url": "https://a"}]},
        ],
    }), encoding="utf-8")
    facts = build_site_facts.build(events, None, "0.1.1", "test")
    assert facts["events"] == {
        "total": 2, "confirmed": 0, "documented": 1, "pending": 1,
        "categories": 2, "source_links": 2, "coordinates": 1, "unlocated": 1,
    }
    assert facts["primary"] == {"sources": 0, "documents": 0, "rows": []}


def test_current_docs_are_not_stale() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert "23 eventos" not in readme
    assert "11 pendientes" not in readme
    assert "23 eventos" not in changelog
    assert "11 pendientes" not in changelog
