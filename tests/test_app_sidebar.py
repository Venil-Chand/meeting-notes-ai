import os
import meeting_notes
from streamlit.testing.v1 import AppTest


def test_version_and_privacy_in_sidebar():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    side = " ".join(e.value for e in list(at.sidebar.caption) + list(at.sidebar.markdown))
    assert meeting_notes.__version__ in side and "stay on this computer" in side, side


def test_version_is_100():
    assert meeting_notes.__version__ == '1.0.0'
