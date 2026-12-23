import os
from streamlit.testing.v1 import AppTest

os.environ["MEETING_NOTES_FAKE_MODEL"] = "broken"
at = AppTest.from_file(os.path.abspath("app.py"))
at.session_state["transcript"] = "Alex: hello there\nPriya: hi"
at.run(timeout=60)
[b for b in at.button if b.label == "Generate notes"][0].click().run()
assert not (errors := [e.message for e in at.exception]), errors
assert at.error and "could not be read" in at.error[0].value
assert "notes" not in at.session_state or at.session_state["notes"] is None
