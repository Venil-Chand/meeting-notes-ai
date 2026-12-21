import os

from streamlit.testing.v1 import AppTest


def test_sidebar_fake_model():
    """Test sidebar with fake model environment."""
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    box = [s for s in at.sidebar.selectbox if s.label == "Ollama model"][0]
    assert list(box.options) == ["fake-model"] and box.value == "fake-model"
    t = [n for n in at.sidebar.number_input if n.label == "Timeout (seconds)"][0]
    assert t.value == 120 and t.min == 10 and t.max == 900
    del os.environ["MEETING_NOTES_FAKE_MODEL"]


def test_sidebar_ollama_not_running():
    """Test sidebar when Ollama is not running."""
    os.environ["MEETING_NOTES_OLLAMA_URL"] = "http://127.0.0.1:9"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert any("Ollama" in w.value for w in at.sidebar.warning), [w.value for w in at.sidebar.warning]
    del os.environ["MEETING_NOTES_OLLAMA_URL"]
