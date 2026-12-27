import os
from streamlit.testing.v1 import AppTest

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"

def test_generate_disabled_without_transcript():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    button = [b for b in at.button if b.label == "Generate notes"][0]
    assert button.disabled, "without a transcript the button is disabled"
    shown = [c.value for c in at.caption].count("Choose a transcript first.")
    assert shown == 1, f"the page shows 'Choose a transcript first.' {shown} times and must show it once"

def test_generate_enabled_with_transcript():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    at.session_state["transcript"] = "Alex: hi"
    at.run(timeout=60)
    button = [b for b in at.button if b.label == "Generate notes"][0]
    assert not button.disabled
