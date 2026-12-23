import os
from streamlit.testing.v1 import AppTest
from meeting_notes.render import progress_message


def test_progress_message_initial():
    assert progress_message("gemma4:e4b") == "Generating notes with gemma4:e4b. This can take a minute on a laptop."


def test_progress_message_part():
    assert progress_message("gemma4:e4b", 2, 3) == "Generating notes with gemma4:e4b: part 2 of 3."


def test_app_uses_progress_message(monkeypatch):
    monkeypatch.setenv("MEETING_NOTES_FAKE_MODEL", "1")
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Priya: I'll check the pricing page by Friday."
    at.run(timeout=60)
    [b for b in at.button if b.label == "Generate notes"][0].click().run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert at.session_state["notes"].action_items and len(at.get("progress")) == 0, "a short meeting leaves no progress bar"
