import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes


def test_clear_notes_on_different_transcript():
    """Verify notes are cleared when transcript changes."""
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Old: meeting"
    at.session_state["notes"] = MeetingNotes(summary="Old meeting notes.")
    at.run(timeout=60)
    
    [r for r in at.radio if r.label == "Transcript source"][0].set_value("Try a sample").run()
    [b for b in at.button if b.label == "Use this sample"][0].click().run()
    
    assert not (errors := [e.message for e in at.exception]), errors
    assert at.session_state["notes"] is None
