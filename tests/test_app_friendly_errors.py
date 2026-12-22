import os
from streamlit.testing.v1 import AppTest


def test_ollama_unreachable_shows_start_message():
    """When Ollama is unreachable, the app shows a friendly message with 'Start Ollama'."""
    os.environ.pop("MEETING_NOTES_FAKE_MODEL", None)
    os.environ["MEETING_NOTES_OLLAMA_URL"] = "http://127.0.0.1:9"
    
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hello\nPriya: hi"
    at.run(timeout=60)
    
    buttons = [b for b in at.button if b.label == "Generate notes"]
    assert buttons and not buttons[0].disabled
    
    buttons[0].click().run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert any("Start Ollama" in e.value for e in list(at.error) + list(at.sidebar.warning))
    
    del os.environ["MEETING_NOTES_OLLAMA_URL"]


def test_generation_error_shows_try_again():
    """When generation fails, the app shows a friendly message with 'Try again'."""
    os.environ.pop("MEETING_NOTES_FAKE_MODEL", None)
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "broken"
    
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hello\nPriya: hi"
    at.run(timeout=60)
    
    [b for b in at.button if b.label == "Generate notes"][0].click().run(timeout=60)
    assert any("Try again" in e.value for e in at.error)
