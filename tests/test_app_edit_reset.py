import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"

def test_reset_to_generated_notes():
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hi"
    at.session_state["notes"] = MeetingNotes(summary="Edited.")
    at.session_state["generated_notes"] = MeetingNotes(summary="Original.")
    at.run(timeout=60)
    [b for b in at.button if b.label == "Reset to generated notes"][0].click().run()
    assert not (errors := [e.message for e in at.exception]), errors
    assert at.session_state["notes"].summary == "Original."
