import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes

def test_undo_delete():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hi"
    at.session_state["notes"] = MeetingNotes(action_items=[{"task": "a"}, {"task": "b"}])
    at.run(timeout=60)
    [b for b in at.button if b.label == "Delete action item 1"][0].click().run()
    [b for b in at.button if b.label == "Undo delete"][0].click().run()
    assert not (errors := [e.message for e in at.exception]), errors
    assert [a.task for a in at.session_state["notes"].action_items] == ["a", "b"]
