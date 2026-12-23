import pytest
from meeting_notes.inputs import preview


def test_preview_short_text():
    assert preview("short text") == "short text"


def test_preview_long_text_cuts_at_word_boundary():
    p = preview("word " * 200, limit=50)
    head = p.split(" (")[0]
    assert len(head) <= 50 and p.endswith("more characters)") and not head.endswith("wor")


def test_preview_long_text_shows_count():
    long_text = "a " * 1000
    p = preview(long_text, limit=20)
    assert "more characters)" in p
