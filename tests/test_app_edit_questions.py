import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes


def test_open_questions_field_exists():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Sam: Who owns QA?"
    at.session_state["notes"] = MeetingNotes(open_questions=[{"text": "Who owns QA?", "quote": "Who owns QA?"}])
    at.run(timeout=60)
    fields = [t.label for t in at.text_area if "per line" in t.label.lower()]
    assert set(fields) <= {"Decisions (one per line)", "Open questions (one per line)"}, f"add only the one field this task names; the page shows {fields}"


def test_open_questions_change_kept():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Sam: Who owns QA?"
    at.session_state["notes"] = MeetingNotes(open_questions=[{"text": "Who owns QA?", "quote": "Who owns QA?"}])
    at.run(timeout=60)
    fields = [t.label for t in at.text_area if "per line" in t.label.lower()]
    assert set(fields) <= {"Decisions (one per line)", "Open questions (one per line)"}, f"add only the one field this task names; the page shows {fields}"
    
    def change(field, text):
        field().input(text).run(timeout=20)
        assert not (errors := [e.message for e in at.exception]), errors
    
    box = lambda: [t for t in at.text_area if t.label == "Open questions (one per line)"][0]
    assert box().value == "Who owns QA?"
    change(box, "Who owns QA?\nWhen do we launch?")
    assert [(q.text, q.quote) for q in at.session_state["notes"].open_questions] == [("Who owns QA?", "Who owns QA?"), ("When do we launch?", "")]


def test_open_questions_clear_kept():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Sam: Who owns QA?"
    at.session_state["notes"] = MeetingNotes(open_questions=[{"text": "Who owns QA?", "quote": "Who owns QA?"}])
    at.run(timeout=60)
    
    def change(field, text):
        field().input(text).run(timeout=20)
        assert not (errors := [e.message for e in at.exception]), errors
    
    box = lambda: [t for t in at.text_area if t.label == "Open questions (one per line)"][0]
    change(box, "")
    assert at.session_state["notes"].open_questions == [], "the second change was lost: Streamlit loses every second change unless st.rerun() follows directly after storing"
