import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
at = AppTest.from_file(os.path.abspath("app.py"))
at.session_state["transcript"] = "Priya: I'll check the pricing page by Friday."
at.session_state["notes"] = MeetingNotes(summary="Draft summary.")
at.run(timeout=60)
box = [t for t in at.text_area if t.label == "Summary"][0]
assert box.value == "Draft summary."
box.input("Edited summary.").run()
assert not (errors := [e.message for e in at.exception]), errors
assert at.session_state["notes"].summary == "Edited summary."
