import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes

def test_delete_action_item_by_id():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hi"
    at.session_state["notes"] = MeetingNotes(action_items=[{"task": "a"}, {"task": "b"}])
    at.run(timeout=60)
    
    buttons = [b for b in at.button if b.label == "Delete action item 1"]
    assert len(buttons) == 1, f"Expected 1 delete button for item 1, found {len(buttons)}"
    
    buttons[0].click().run()
    
    errors = [e.message for e in at.exception]
    assert not errors, f"Errors occurred: {errors}"
    
    action_items = at.session_state["notes"].action_items
    assert len(action_items) == 1, f"Expected 1 action item remaining, found {len(action_items)}"
    assert action_items[0].task == "b", f"Expected task 'b', found '{action_items[0].task}'"
    
    text_inputs = [t for t in at.text_input if t.label.startswith("Task ")]
    assert len(text_inputs) == 1, f"Expected 1 Task input, found {len(text_inputs)}"
    assert text_inputs[0].value == "b", f"Expected value 'b', found '{text_inputs[0].value}'"
