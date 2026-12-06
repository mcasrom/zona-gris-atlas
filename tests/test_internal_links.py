from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"


def _target(page: Path, link: str) -> Path | None:
    if not link or link.startswith(("#", "mailto:", "tel:", "javascript:", "data:")):
        return None
    if link.startswith(("http://", "https://", "//")):
        return None
    clean = unquote(link.split("#", 1)[0].split("?", 1)[0])
    if not clean:
        return None
    if clean.startswith("/"):
        if clean.startswith("/api/"):
            return None
        target = WEB / clean.lstrip("/")
    else:
        target = page.parent / clean
    if target.is_dir():
        target = target / "index.html"
    return target.resolve()


def test_internal_links_exist() -> None:
    broken: list[str] = []
    for page in WEB.rglob("*.html"):
        text = page.read_text(encoding="utf-8", errors="replace")
        for match in re.finditer(r'(?:href|src)="([^"]+)"', text):
            target = _target(page, match.group(1))
            if target is not None and not target.exists():
                broken.append(f"{page.relative_to(WEB)}: {match.group(1)}")
    assert not broken, "\n".join(sorted(broken))
