import os
from streamlit.testing.v1 import AppTest

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"

def test_generate_disabled_without_transcript():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    buttons = [b for b in at.button if b.label == "Generate notes"]
    assert len(buttons) == 1
    assert buttons[0].disabled is True
    captions = [c.value for c in at.caption]
    assert any(c == "Choose a transcript first." for c in captions)


def test_generate_enabled_with_transcript():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    at.session_state["transcript"] = "Alex: hi"
    at.run(timeout=60)
    buttons = [b for b in at.button if b.label == "Generate notes"]
    assert len(buttons) == 1
    assert buttons[0].disabled is False


def test_generate_disabled_stays_disabled_after_run_without_transcript():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    buttons = [b for b in at.button if b.label == "Generate notes"]
    assert len(buttons) == 1
    assert buttons[0].disabled is True
