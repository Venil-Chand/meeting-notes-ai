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


def test_caption_no_ellipsis():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    caption_text = at.caption[0].value
    assert "..." not in caption_text, f"Caption should not contain ellipsis: {caption_text}"


def test_caption_ends_with_period():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    caption_text = at.caption[0].value
    assert caption_text.rstrip().endswith("."), f"Caption should end with a period: {caption_text}"
