import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes


def test_edit_decisions_text_area():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: We agreed to launch on Tuesday."
    at.session_state["notes"] = MeetingNotes(decisions=[{"text": "Launch on Tuesday", "quote": "We agreed to launch on Tuesday."}])
    at.run(timeout=60)
    box = [t for t in at.text_area if t.label == "Decisions (one per line)"][0]
    assert box.value == "Launch on Tuesday"
    box.input("Launch on Tuesday\nKeep the logo").run()
    assert not (errors := [e.message for e in at.exception]), errors
    assert [(d.text, d.quote) for d in at.session_state["notes"].decisions] == [("Launch on Tuesday", "We agreed to launch on Tuesday."), ("Keep the logo", "")]
