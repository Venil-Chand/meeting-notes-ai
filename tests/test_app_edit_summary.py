import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"


def test_edit_summary_keeps_changes():
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Priya: I'll check the pricing page by Friday."
    at.session_state["notes"] = MeetingNotes(summary="Draft summary.")
    at.run(timeout=60)

    def change(field, text):
        field().input(text).run(timeout=20)
        assert not (errors := [e.message for e in at.exception]), errors

    box = lambda: [t for t in at.text_area if t.label == "Summary"][0]
    assert box().value == "Draft summary."
    for text in ("Edited summary.", "Edited twice.", "Edited a third time."):
        change(box, text)
        assert at.session_state["notes"].summary == text, f"the change to '{text}' was lost: Streamlit loses every second change unless st.rerun() follows directly after storing"

    change(box, "Edited a third time.  ")
    assert at.session_state["notes"].summary == "Edited a third time."
