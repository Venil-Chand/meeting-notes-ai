import os
from streamlit.testing.v1 import AppTest


def test_sidebar_how_it_works():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    exp = [e for e in at.sidebar.expander if e.label == "How it works"]
    assert exp and "Ollama" in " ".join(m.value for m in exp[0].markdown)


def test_sidebar_how_it_works_steps():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    exp = [e for e in at.sidebar.expander if e.label == "How it works"]
    assert len(exp) > 0
    content = " ".join(m.value for m in exp[0].markdown)
    assert "1." in content and "2." in content and "3." in content


def test_sidebar_how_it_works_privacy():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    exp = [e for e in at.sidebar.expander if e.label == "How it works"]
    assert len(exp) > 0
    content = " ".join(m.value for m in exp[0].markdown)
    assert "private" in content.lower() or "local" in content.lower() or "never leaves" in content.lower()
