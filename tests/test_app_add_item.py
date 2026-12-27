import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"


def test_add_action_item_button():
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hi"
    at.session_state["notes"] = MeetingNotes(action_items=[{"task": "a"}])
    at.run(timeout=60)
    
    buttons = [b for b in at.button if b.label == "Add action item"]
    assert len(buttons) == 1, f"Expected one 'Add action item' button, found {len(buttons)}"
    
    buttons[0].click().run()
    
    assert not (errors := [e.message for e in at.exception]), errors
    assert [a.task for a in at.session_state["notes"].action_items] == ["a", "New action item"]
    assert [t for t in at.text_input if t.label == "Task 2"][0].value == "New action item"
