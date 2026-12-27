import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes


def test_delete_action_item():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hi"
    at.session_state["notes"] = MeetingNotes(action_items=[{"task": "a"}, {"task": "b"}])
    at.run(timeout=60)
    [b for b in at.button if b.label == "Delete action item 1"][0].click().run()
    assert not (errors := [e.message for e in at.exception]), errors
    assert [a.task for a in at.session_state["notes"].action_items] == ["b"]
    assert [t.value for t in at.text_input if t.label.startswith("Task ")] == ["b"]


def test_delete_second_action_item():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hi"
    at.session_state["notes"] = MeetingNotes(action_items=[{"task": "a"}, {"task": "b"}])
    at.run(timeout=60)
    [b for b in at.button if b.label == "Delete action item 2"][0].click().run()
    assert not (errors := [e.message for e in at.exception]), errors
    assert [a.task for a in at.session_state["notes"].action_items] == ["a"]
    assert [t.value for t in at.text_input if t.label.startswith("Task ")] == ["a"]


def test_delete_nonexistent_action_item():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hi"
    at.session_state["notes"] = MeetingNotes(action_items=[{"task": "a"}])
    at.run(timeout=60)
    # No delete button for item 2 should exist, so this test just checks that the app doesn't crash
    assert len([b for b in at.button if b.label == "Delete action item 2"]) == 0
