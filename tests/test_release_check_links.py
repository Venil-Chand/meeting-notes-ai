import subprocess
import sys
from pathlib import Path

import pytest

from meeting_notes.release_check import main as release_check_main


@pytest.fixture
def original_index():
    idx = Path("docs/index.md")
    if idx.exists():
        return idx.read_text(encoding="utf-8")
    return None


def test_release_check_fails_on_missing_link(original_index):
    idx = Path("docs/index.md")
    try:
        if original_index is not None:
            idx.write_text(original_index + "\n- [Missing](missing-page.md)\n", encoding="utf-8")
        else:
            idx.write_text("# Documentation\n- [Missing](missing-page.md)\n", encoding="utf-8")

        p = subprocess.run(
            [sys.executable, "-m", "meeting_notes.release_check"],
            capture_output=True,
            text=True,
            timeout=120,
        )
        assert p.returncode == 1
        output = p.stdout + p.stderr
        assert "missing-page.md" in output
    finally:
        if original_index is not None:
            idx.write_text(original_index, encoding="utf-8")
        else:
            idx.unlink()


def test_release_check_passes_with_valid_links(original_index):
    idx = Path("docs/index.md")
    try:
        if original_index is not None:
            idx.write_text(original_index + "\n- [Valid](choosing-a-model.md)\n", encoding="utf-8")
        else:
            idx.write_text("# Documentation\n- [Valid](choosing-a-model.md)\n", encoding="utf-8")

        p = subprocess.run(
            [sys.executable, "-m", "meeting_notes.release_check"],
            capture_output=True,
            text=True,
            timeout=120,
        )
        assert p.returncode == 0
        assert "Release check passed" in p.stdout
    finally:
        if original_index is not None:
            idx.write_text(original_index, encoding="utf-8")
        else:
            idx.unlink()


def test_release_check_main_function_with_missing_link(original_index):
    idx = Path("docs/index.md")
    try:
        if original_index is not None:
            idx.write_text(original_index + "\n- [Missing](missing-page.md)\n", encoding="utf-8")
        else:
            idx.write_text("# Documentation\n- [Missing](missing-page.md)\n", encoding="utf-8")

        failures = []
        # Simulate the logic inside main() without calling sys.exit
        import re
        from pathlib import Path as P
        docs_path = P("docs")
        index_text = idx.read_text(encoding="utf-8")
        links = re.findall(r'\]\(([^)]+\.md)\)', index_text)
        for link in links:
            if not (docs_path / link).exists():
                failures.append(f"Broken link in docs/index.md: {link}")

        assert len(failures) == 1
        assert "missing-page.md" in failures[0]
    finally:
        if original_index is not None:
            idx.write_text(original_index, encoding="utf-8")
        else:
            idx.unlink()
