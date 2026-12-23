import os
from streamlit.testing.v1 import AppTest

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"

at = AppTest.from_file(os.path.abspath("app.py"))
at.session_state["transcript"] = "Alex: We talked about the roadmap in detail today.\n" * 400 + "Priya: I'll check the pricing page by Friday."
at.run(timeout=60)
[b for b in at.button if b.label == "Generate notes"][0].click().run(timeout=120)
assert not (errors := [e.message for e in at.exception]), errors
assert at.session_state["notes"].action_items and len(at.get("progress")) >= 1
