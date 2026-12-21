import pytest
from meeting_notes.inputs import preview


def test_preview_short_text():
    assert preview("short text") == "short text"


def test_preview_long_text_limit_50():
    p = preview("word " * 200, limit=50)
    head = p.split(" (")[0]
    assert len(head) <= 50 and p.endswith("more characters)") and not head.endswith("wor")


def test_preview_cut_at_word_boundary():
    text = "This is a very long transcript that should be cut at a word boundary."
    result = preview(text, limit=30)
    assert result.startswith("This is a v")
    assert "more characters)" in result


def test_preview_empty_string():
    assert preview("") == ""
