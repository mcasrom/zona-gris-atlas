import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_web_counts_are_coherent() -> None:
    result = subprocess.run(
        [sys.executable, "scripts/check_web_counts.py", "web"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
