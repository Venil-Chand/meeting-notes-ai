import os
from streamlit.testing.v1 import AppTest
from meeting_notes.samples import SAMPLES


def test_use_sample_button():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    [r for r in at.radio if r.label == "Transcript source"][0].set_value("Try a sample").run()
    [s for s in at.selectbox if s.label == "Sample transcript"][0].set_value("Pricing check-in").run()
    [b for b in at.button if b.label == "Use this sample"][0].click().run()
    assert not (errors := [e.message for e in at.exception]), errors
    assert at.session_state["transcript"] == SAMPLES["Pricing check-in"].strip()
    assert any(s.value.startswith("Transcript ready: ") for s in at.success)
