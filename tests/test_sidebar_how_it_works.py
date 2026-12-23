import os
from streamlit.testing.v1 import AppTest


def test_t0211_r1():
    """Check that the sidebar shows a 'How it works' expander with Ollama mention."""
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    exp = [e for e in at.sidebar.expander if e.label == "How it works"]
    assert exp and "Ollama" in " ".join(m.value for m in exp[0].markdown)
