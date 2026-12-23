import pytest
from meeting_notes.inputs import validate_transcript, MAX_CHARS


def test_max_chars_value():
    assert MAX_CHARS == 200_000


def test_validate_short_text():
    text = "A: " + "x" * 100
    result = validate_transcript(text)
    assert result.startswith("A: ")


def test_validate_long_text_raises_error():
    long_text = "A: " + "x" * MAX_CHARS
    with pytest.raises(ValueError) as exc_info:
        validate_transcript(long_text)
    assert "200,000" in str(exc_info.value)
