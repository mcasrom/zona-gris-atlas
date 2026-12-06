from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITEMAP = ROOT / "web" / "sitemap.xml"


def test_sitemap_includes_public_archives() -> None:
    text = SITEMAP.read_text(encoding="utf-8")
    for expected in (
        "https://zonagris.pruebapublica.com/alcance.html",
        "https://zonagris.pruebapublica.com/mes/2026-12.html",
        "https://zonagris.pruebapublica.com/mes/2026-11.html",
        "https://zonagris.pruebapublica.com/aeropuertos/",
        "https://zonagris.pruebapublica.com/aeropuertos/2026-11.html",
    ):
        assert expected in text
    assert text.count("<loc>") >= 49


def test_sitemap_excludes_noindex() -> None:
    text = SITEMAP.read_text(encoding="utf-8")
    for excluded in ("/revision.html", "/noviembre-2026.html", "/404.html"):
        assert excluded not in text
