import os
from streamlit.testing.v1 import AppTest


def test_unreachable_ollama_shows_friendly_error():
    """When Ollama is unreachable, the app shows a friendly error mentioning 'Start Ollama'."""
    os.environ.pop("MEETING_NOTES_FAKE_MODEL", None)
    os.environ["MEETING_NOTES_OLLAMA_URL"] = "http://127.0.0.1:9"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hello\nPriya: hi"
    at.run(timeout=60)
    buttons = [b for b in at.button if b.label == "Generate notes"]
    if buttons and not buttons[0].disabled:
        buttons[0].click().run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert any("Start Ollama" in e.value for e in list(at.error) + list(at.sidebar.warning))
    del os.environ["MEETING_NOTES_OLLAMA_URL"]


def test_fake_model_broken_shows_friendly_error():
    """When the fake model is 'broken', the app shows a friendly error mentioning 'Try again'."""
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "broken"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hello\nPriya: hi"
    at.run(timeout=60)
    [b for b in at.button if b.label == "Generate notes"][0].click().run(timeout=60)
    assert any("Try again" in e.value for e in at.error)


def test_fake_model_1_shows_friendly_error():
    """When the fake model is '1' and raises RuntimeError, the app shows a friendly error mentioning 'Something went wrong'."""
    from meeting_notes.fake_client import FakeOllamaClient
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    def fail(*args, **kwargs):
        raise RuntimeError("disk full")
    original, FakeOllamaClient.chat_json = FakeOllamaClient.chat_json, fail
    try:
        at = AppTest.from_file(os.path.abspath("app.py"))
        at.session_state["transcript"] = "Alex: hello\nPriya: hi"
        at.run(timeout=60)
        [b for b in at.button if b.label == "Generate notes"][0].click().run(timeout=60)
        assert not (errors := [e.message for e in at.exception]), errors
        assert any("Something went wrong" in e.value for e in at.error), [e.value for e in at.error]
    finally:
        FakeOllamaClient.chat_json = original
