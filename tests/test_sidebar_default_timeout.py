import os
from streamlit.testing.v1 import AppTest


def test_t0211_15_default_timeout_is_300():
    """Verify that the default timeout is 300 seconds."""
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    field = [n for n in at.sidebar.number_input if n.label == "Timeout (seconds)"][0]
    assert (field.value, field.min, field.max) == (300, 10, 900), (field.value, field.min, field.max)


def test_t0211_15_timeout_limits():
    """Verify that the timeout limits are still 10 and 900."""
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    field = [n for n in at.sidebar.number_input if n.label == "Timeout (seconds)"][0]
    assert field.min == 10 and field.max == 900, (field.min, field.max)


def test_t0211_15_timeout_can_be_changed():
    """Verify that the timeout can be changed by the user."""
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    field = [n for n in at.sidebar.number_input if n.label == "Timeout (seconds)"][0]
    field.set_value(450).run()
    assert field.value == 450, f"Expected 450, got {field.value}"
