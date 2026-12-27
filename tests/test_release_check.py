import os
import subprocess
import sys
import tempfile

import pytest

from meeting_notes.release_check import main


def test_missing_requirements_and_docs(tmp_path):
    """Both requirements.txt and docs folder are missing."""
    with tempfile.TemporaryDirectory() as d:
        p = subprocess.run(
            [sys.executable, "-m", "meeting_notes.release_check"],
            capture_output=True,
            text=True,
            timeout=120,
            cwd=d,
            env={**os.environ, "PYTHONPATH": os.getcwd()},
        )
        assert p.returncode == 1
        assert "requirements.txt" in p.stdout
        assert "docs" in p.stdout


def test_unpinned_requirement(tmp_path):
    """A requirement without '==' should fail."""
    with tempfile.TemporaryDirectory() as d:
        req_file = os.path.join(d, "requirements.txt")
        docs_dir = os.path.join(d, "docs")

        with open(req_file, "w", encoding="utf-8") as f:
            f.write("streamlit==1.0\n\n# a comment\npydantic\n")

        os.mkdir(docs_dir)

        p = subprocess.run(
            [sys.executable, "-m", "meeting_notes.release_check"],
            capture_output=True,
            text=True,
            timeout=120,
            cwd=d,
            env={**os.environ, "PYTHONPATH": os.getcwd()},
        )
        assert p.returncode == 1
        assert "pydantic" in p.stdout
        assert "passed" not in p.stdout
        assert "a comment" not in p.stdout


def test_valid_requirements(tmp_path):
    """Pinned requirements and docs folder should pass."""
    with tempfile.TemporaryDirectory() as d:
        req_file = os.path.join(d, "requirements.txt")
        docs_dir = os.path.join(d, "docs")

        with open(req_file, "w", encoding="utf-8") as f:
            f.write("streamlit==1.0\npydantic==2.0\n")

        os.mkdir(docs_dir)

        p = subprocess.run(
            [sys.executable, "-m", "meeting_notes.release_check"],
            capture_output=True,
            text=True,
            timeout=120,
            cwd=d,
            env={**os.environ, "PYTHONPATH": os.getcwd()},
        )
        assert p.returncode == 0
        assert "Release check passed" in p.stdout


def test_main_returns_systemexit(tmp_path):
    """main() should raise SystemExit with the correct code."""
    with tempfile.TemporaryDirectory() as d:
        req_file = os.path.join(d, "requirements.txt")
        docs_dir = os.path.join(d, "docs")

        with open(req_file, "w", encoding="utf-8") as f:
            f.write("pydantic\n")

        os.mkdir(docs_dir)

        # Change directory to the temp folder so relative paths work
        original_cwd = os.getcwd()
        try:
            os.chdir(d)
            with pytest.raises(SystemExit) as exc_info:
                main()
            assert exc_info.value.code == 1
        finally:
            os.chdir(original_cwd)
