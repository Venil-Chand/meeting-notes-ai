import os
from streamlit.testing.v1 import AppTest


def test_default_timeout_is_300():
    """Verify the default timeout value is 300 seconds."""
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    field = [n for n in at.sidebar.number_input if n.label == "Timeout (seconds)"][0]
    assert (field.value, field.min, field.max) == (300, 10, 900), (field.value, field.min, field.max)
    del os.environ["MEETING_NOTES_FAKE_MODEL"]
