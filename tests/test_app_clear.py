import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"

def test_clear_button_removes_session_state_keys():
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Priya: secret plans"
    at.session_state["notes"] = MeetingNotes(summary="secret")
    at.run(timeout=60)
    
    buttons = [b for b in at.button if b.label == "Clear transcript and results"]
    assert len(buttons) == 1, f"Expected exactly one clear button, found {len(buttons)}"
    
    buttons[0].click().run(timeout=60)
    
    assert not (errors := [e.message for e in at.exception]), errors
    
    for key in ("transcript", "notes", "generated_notes", "edited", "last_error"):
        assert key not in at.session_state or not at.session_state[key], key
