import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes


def test_edit_open_questions():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Sam: Who owns QA?"
    at.session_state["notes"] = MeetingNotes(open_questions=[{"text": "Who owns QA?", "quote": "Who owns QA?"}])
    at.run(timeout=60)
    [t for t in at.text_area if t.label == "Open questions (one per line)"][0].input("").run()
    assert not (errors := [e.message for e in at.exception]), errors
    assert at.session_state["notes"].open_questions == []


def test_edit_open_questions_with_text():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Sam: Who owns QA?"
    at.session_state["notes"] = MeetingNotes(open_questions=[{"text": "Who owns QA?", "quote": "Who owns QA?"}])
    at.run(timeout=60)
    [t for t in at.text_area if t.label == "Open questions (one per line)"][0].input("New question").run()
    assert not (errors := [e.message for e in at.exception]), errors
    assert at.session_state["notes"].open_questions[0].text == "New question"


def test_edit_open_questions_preserves_quote():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Sam: Who owns QA?"
    at.session_state["notes"] = MeetingNotes(open_questions=[{"text": "Who owns QA?", "quote": "Original quote"}])
    at.run(timeout=60)
    [t for t in at.text_area if t.label == "Open questions (one per line)"][0].input("Who owns QA?").run()
    assert not (errors := [e.message for e in at.exception]), errors
    assert at.session_state["notes"].open_questions[0].quote == "Original quote"
