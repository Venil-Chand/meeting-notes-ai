import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"


def test_undo_delete():
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hi"
    at.session_state["notes"] = MeetingNotes(action_items=[{"task": "a"}, {"task": "b"}, {"task": "c"}])
    at.session_state["generated_notes"] = at.session_state["notes"].model_copy(deep=True)
    at.run(timeout=60)

    def press(label):
        for button in [b for b in at.button if b.label == label]:
            button.click().run(timeout=60)
        assert not (errors := [e.message for e in at.exception]), errors

    tasks = lambda: [a.task for a in at.session_state["notes"].action_items]

    press("Delete action item 2")
    assert tasks() == ["a", "c"], tasks()

    press("Undo delete")
    assert tasks() == ["a", "b", "c"], "the item goes back to its old position"

    press("Undo delete")
    assert tasks() == ["a", "b", "c"], "one deletion can be undone only once"

    press("Delete action item 2")
    press("Reset to generated notes")
    press("Undo delete")
    assert tasks() == ["a", "b", "c"], "Reset has brought the item back already, so it must forget last_deleted"
