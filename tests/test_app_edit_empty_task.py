import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes


def test_clearing_task_shows_error_and_keeps_value():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Priya: I'll check the pricing page by Friday."
    at.session_state["notes"] = MeetingNotes(action_items=[{"task": "Check the pricing page", "owner": "Priya"}])
    at.run(timeout=60)
    [t for t in at.text_input if t.label == "Task 1"][0].input("   ").run()
    assert not (errors := [e.message for e in at.exception]), errors
    assert any(e.value == "Task 1 cannot be empty." for e in at.error)
    assert at.session_state["notes"].action_items[0].task == "Check the pricing page"


def test_clearing_task_shows_error_and_keeps_value_with_spaces():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Priya: I'll check the pricing page by Friday."
    at.session_state["notes"] = MeetingNotes(action_items=[{"task": "Check the pricing page", "owner": "Priya"}])
    at.run(timeout=60)
    [t for t in at.text_input if t.label == "Task 1"][0].input("   ").run()
    assert not (errors := [e.message for e in at.exception]), errors
    assert any(e.value == "Task 1 cannot be empty." for e in at.error)
    assert at.session_state["notes"].action_items[0].task == "Check the pricing page"


def test_clearing_task_shows_error_and_keeps_value_with_newline():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Priya: I'll check the pricing page by Friday."
    at.session_state["notes"] = MeetingNotes(action_items=[{"task": "Check the pricing page", "owner": "Priya"}])
    at.run(timeout=60)
    [t for t in at.text_input if t.label == "Task 1"][0].input("   ").run()
    assert not (errors := [e.message for e in at.exception]), errors
    assert any(e.value == "Task 1 cannot be empty." for e in at.error)
    assert at.session_state["notes"].action_items[0].task == "Check the pricing page"
