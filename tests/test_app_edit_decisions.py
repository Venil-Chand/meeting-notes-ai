import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"


def test_decisions_field_exists_and_changes_saved():
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: We agreed to launch on Tuesday."
    at.session_state["notes"] = MeetingNotes(decisions=[{"text": "Launch on Tuesday", "quote": "We agreed to launch on Tuesday."}])
    at.run(timeout=60)
    fields = [t.label for t in at.text_area if "per line" in t.label.lower()]
    assert set(fields) <= {"Decisions (one per line)", "Open questions (one per line)"}, f"add only the one field this task names; the page shows {fields}"
    def change(field, text):
        field().input(text).run(timeout=20)
        assert not (errors := [e.message for e in at.exception]), errors
    box = lambda: [t for t in at.text_area if t.label == "Decisions (one per line)"][0]
    assert box().value == "Launch on Tuesday"
    change(box, "Launch on Tuesday\nKeep the old logo")
    change(box, "Launch on Tuesday\nKeep the logo\n\n")
    assert [d.text for d in at.session_state["notes"].decisions] == ["Launch on Tuesday", "Keep the logo"], "the second change was lost: Streamlit loses every second change unless st.rerun() follows directly after storing"
    change(box, "\nLaunch on Tuesday\nKeep the logo")
    assert [(d.text, d.quote) for d in at.session_state["notes"].decisions] == [("Launch on Tuesday", "We agreed to launch on Tuesday."), ("Keep the logo", "")]
