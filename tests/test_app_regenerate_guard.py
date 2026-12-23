import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes
os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
at = AppTest.from_file(os.path.abspath("app.py"))
at.session_state["transcript"] = "Priya: I'll check the pricing page by Friday."
at.session_state["notes"] = MeetingNotes(summary="Draft.")
at.run(timeout=60)
[t for t in at.text_area if t.label == "Summary"][0].input("My careful edit.").run()
[b for b in at.button if b.label == "Generate notes"][0].click().run()
assert not (errors := [e.message for e in at.exception]), errors
assert at.session_state["notes"].summary == "My careful edit."
assert any("Replace my edits" in w.value for w in at.warning)
[c for c in at.checkbox if c.label == "Replace my edits"][0].check().run()
[b for b in at.button if b.label == "Generate notes"][0].click().run()
assert at.session_state["notes"].summary != "My careful edit."
