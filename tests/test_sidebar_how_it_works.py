import os
from streamlit.testing.v1 import AppTest

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"


def test_sidebar_how_it_works_expander_exists():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    exp = [e for e in at.sidebar.expander if e.label == "How it works"]
    assert len(exp) == 1, "the sidebar has one st.sidebar.expander('How it works')"


def test_sidebar_how_it_works_text_content():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    exp = [e for e in at.sidebar.expander if e.label == "How it works"]
    assert len(exp) == 1, "the sidebar has one st.sidebar.expander('How it works')"
    text = " ".join(m.value for m in exp[0].markdown)
    for words in ("1. ", "2. ", "3. ", "Ollama", "stay on this computer"):
        assert words in text, f"{words!r} is missing in the steps: {text!r}"


def test_sidebar_how_it_works_steps_format():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    exp = [e for e in at.sidebar.expander if e.label == "How it works"]
    assert len(exp) == 1, "the sidebar has one st.sidebar.expander('How it works')"
    text = " ".join(m.value for m in exp[0].markdown)
    assert "1. Choose a transcript" in text, "Step 1 is missing or incorrect"
    assert "2. Ollama writes the notes while the words stay on this computer" in text, "Step 2 is missing or incorrect"
    assert "3. Compare the notes with the quotes, edit and download them" in text, "Step 3 is missing or incorrect"
