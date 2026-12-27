import os
import meeting_notes
from streamlit.testing.v1 import AppTest


def test_version_string():
    assert meeting_notes.__version__ == "1.0.0"


def test_version_in_sidebar():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    side = " ".join(e.value for e in list(at.sidebar.caption) + list(at.sidebar.markdown))
    assert "1.0.0" in side, f"Version 1.0.0 not found in sidebar: {side}"
