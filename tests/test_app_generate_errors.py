import os
from streamlit.testing.v1 import AppTest


def test_error_on_fake_model():
    """When the fake model is broken, an error message is shown and no stack trace."""
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "broken"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hello there\nPriya: hi"
    at.run(timeout=60)
    [b for b in at.button if b.label == "Generate notes"][0].click().run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert at.error and len(at.error[0].value.split()) >= 5, [e.value for e in at.error]
    assert "notes" not in at.session_state or at.session_state["notes"] is None


def test_error_on_runtime_exception():
    """When the model raises a RuntimeError, it is caught and shown as an error."""
    from meeting_notes.fake_client import FakeOllamaClient
    
    def fail(*args, **kwargs):
        raise RuntimeError("disk full")
    
    original = FakeOllamaClient.chat_json
    FakeOllamaClient.chat_json = fail
    
    try:
        os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
        at = AppTest.from_file(os.path.abspath("app.py"))
        at.session_state["transcript"] = "Alex: hello\nPriya: hi"
        at.run(timeout=60)
        [b for b in at.button if b.label == "Generate notes"][0].click().run(timeout=60)
        assert not (errors := [e.message for e in at.exception]), errors
        assert at.error, 'a failure must be shown with st.error'
    finally:
        FakeOllamaClient.chat_json = original
