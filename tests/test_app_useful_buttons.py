import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"


def test_undo_delete_and_reset_buttons_appear_only_when_needed():
    at = AppTest.from_file(os.path.abspath("app.py"))
    notes = MeetingNotes(summary="Draft.", action_items=[{"task": "a"}, {"task": "b"}])
    at.session_state["transcript"] = "Alex: hi"
    at.session_state["notes"] = notes
    at.session_state["generated_notes"] = notes.model_copy(deep=True)
    at.run(timeout=60)
    
    names = lambda: [b.label for b in at.button]
    press = lambda label: [b for b in at.button if b.label == label][0].click().run()
    tasks = lambda: [a.task for a in at.session_state["notes"].action_items]
    
    idle = [n for n in names() if n in ("Undo delete", "Reset to generated notes", "Move action item 2 down")]
    assert not idle, idle
    
    press("Delete action item 1")
    assert at.session_state["edited"] is True, "a deletion is an edit"
    assert "Undo delete" in names() and "Reset to generated notes" in names(), names()
    
    press("Undo delete")
    assert tasks() == ["a", "b"] and "Undo delete" not in names()
    
    at.session_state["edited"] = False
    press("Add action item")
    assert at.session_state["edited"] is True, "an added item is an edit"
    press("Reset to generated notes")
    assert tasks() == ["a", "b"] and not at.session_state["edited"] and "Reset to generated notes" not in names()
    
    assert not (errors := [e.message for e in at.exception]), errors
