import pytest
from meeting_notes.inputs import validate_transcript, MAX_CHARS


def test_max_chars_constant():
    assert MAX_CHARS == 200_000


def test_validate_short_text():
    result = validate_transcript("A: " + "x" * 100)
    assert result.startswith("A: ")


def test_validate_long_text_raises():
    long_text = "A: " + "x" * MAX_CHARS
    with pytest.raises(ValueError, match="200,000"):
        validate_transcript(long_text)
