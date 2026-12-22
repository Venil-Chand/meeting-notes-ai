import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes


def test_edited_flag_on_summary_change():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hi"
    at.session_state["notes"] = MeetingNotes(summary="Draft.")
    at.run(timeout=60)
    assert "edited" not in at.session_state or not at.session_state["edited"]
    [t for t in at.text_area if t.label == "Summary"][0].input("Changed.").run()
    assert at.session_state["edited"] is True


def test_edited_flag_not_set_on_generate():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hi"
    at.run(timeout=60)
    assert "edited" not in at.session_state or not at.session_state["edited"]


def test_edited_flag_reset_after_generate():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hi"
    at.run(timeout=60)
    assert "edited" not in at.session_state or not at.session_state["edited"]
