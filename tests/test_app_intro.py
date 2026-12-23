import os
import re
from streamlit.testing.v1 import AppTest


def test_page_title_and_caption():
    src = open("app.py", encoding="utf-8").read()
    assert re.search(r"set_page_config\(\s*page_title\s*=\s*['\"]Meeting Notes AI['\"]", src), "name the browser tab with st.set_page_config(page_title=...)"
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    intro = at.caption[0].value
    for words in ("summary", "decisions", "action items", "open questions", "your computer"):
        assert words in intro.lower(), (words, intro)
    assert "..." not in intro and intro.rstrip().endswith("."), intro


def test_sample_picker_present():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert len(at.selectbox[0].options) > 0, "Sample picker should list samples"


def test_no_errors_on_load():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
