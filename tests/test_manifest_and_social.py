from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"


def test_manifest_icons_exist() -> None:
    manifest = json.loads((WEB / "site.webmanifest").read_text(encoding="utf-8"))
    assert manifest["icons"], "el manifest no declara iconos"
    for icon in manifest["icons"]:
        path = WEB / icon["src"].lstrip("/")
        assert path.is_file(), f"falta {icon['src']}"
        with Image.open(path) as image:
            assert f"{image.width}x{image.height}" == icon["sizes"]


def test_social_pages_have_og_image() -> None:
    for name in ("grafo.html", "relaciones.html", "suscribirse.html"):
        text = (WEB / name).read_text(encoding="utf-8")
        assert 'property="og:image"' in text, name
        assert 'name="twitter:image"' in text, name


def test_home_has_spanish_english_alternates() -> None:
    text = (WEB / "index.html").read_text(encoding="utf-8")
    assert 'hreflang="es"' in text
    assert 'hreflang="en"' in text
    assert 'hreflang="x-default"' in text
