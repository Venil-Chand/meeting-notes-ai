import pytest
from meeting_notes.inputs import validate_transcript


def test_validate_normal_text():
    text = "Alex: hi\tthere\nPriya: ok"
    assert validate_transcript(text) == text


def test_validate_rejects_nul():
    with pytest.raises(ValueError, match="binary"):
        validate_transcript("Alex: hi\x00there")


def test_validate_normal_with_tabs_and_newlines():
    text = "Line1\t\nLine2\r\n"
    result = validate_transcript(text)
    assert '\x00' not in result


def test_validate_rejects_nul_in_middle():
    with pytest.raises(ValueError, match="binary"):
        validate_transcript("Start\x00Middle")
