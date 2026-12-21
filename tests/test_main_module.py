import subprocess
import sys
from pathlib import Path

THIS_DIR = Path(__file__).parent.parent
MEETING_NOTES_DIR = THIS_DIR / 'meeting_notes'
TESTS_DIR = THIS_DIR


def test_main_module_runs():
    out = subprocess.run(
        [sys.executable, '-m', 'meeting_notes'],
        capture_output=True, text=True, cwd=THIS_DIR
    )
    assert out.returncode == 0 and "streamlit run app.py" in out.stdout, out


def test_main_module_exits_clean():
    out = subprocess.run(
        [sys.executable, '-m', 'meeting_notes'],
        capture_output=True, text=True, cwd=THIS_DIR
    )
    assert out.returncode == 0
