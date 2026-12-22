import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"

def test_all_widgets_have_help():
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Priya: I'll check the pricing page by Friday."
    at.session_state["notes"] = MeetingNotes(action_items=[{"task": "a"}])
    at.run(timeout=60)
    
    widgets = list(at.text_area) + list(at.text_input) + list(at.selectbox) + list(at.radio) + list(at.number_input) + list(at.date_input)
    assert len(widgets) >= 6
    
    missing = [w.label for w in widgets if not (w.help or "").strip()]
    assert not missing, missing
