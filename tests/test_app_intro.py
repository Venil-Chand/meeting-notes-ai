import os
import re
from streamlit.testing.v1 import AppTest


def test_page_title_and_caption():
    src = open("app.py", encoding="utf-8").read()
    assert re.search(r"set_page_config\(\s*page_title\s*=\s*['\"]Meeting Notes AI['\"]", src), "name the browser tab with st.set_page_config(page_title=...)"
    assert src.count("set_page_config(") == 1, "app.py calls st.set_page_config more than once; keep only the call directly below the last import"
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    intro = at.caption[0].value
    for words in ("summary", "decisions", "action items", "open questions", "your computer"):
        assert words in intro.lower(), (words, intro)
    assert "..." not in intro and intro.rstrip().endswith("."), intro


def test_caption_exists():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert len(at.caption) > 0, "caption[0] should exist"
