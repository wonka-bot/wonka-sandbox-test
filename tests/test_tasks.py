"""Run each language's solutions through make, so Wonka's pytest gate sees them."""

import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
LANGUAGES = ["rust", "cpp", "go", "node", "python"]


@pytest.mark.parametrize("language", LANGUAGES)
def test_solutions(language: str) -> None:
    if not any((ROOT / "solutions" / language).glob("sol-task-*")):
        pytest.skip(f"no {language} solution yet")
    result = subprocess.run(
        ["make", f"test-{language}"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
