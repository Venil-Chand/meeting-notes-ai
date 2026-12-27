import pytest
from meeting_notes.inputs import validate_transcript


def test_validate_transcript_with_null_byte():
    """Test that a NUL character raises ValueError with 'binary' in the message."""
    text = "Alex: hi\x00there"
    with pytest.raises(ValueError) as exc_info:
        validate_transcript(text)
    assert "binary" in str(exc_info.value).lower()


def test_validate_transcript_with_normal_newlines():
    """Test that normal newlines and tabs are accepted."""
    text = "Alex: hi\tthere\nPriya: ok"
    result = validate_transcript(text)
    assert result == "Alex: hi\tthere\nPriya: ok"


def test_validate_transcript_with_mixed_line_endings():
    """Test that mixed line endings are normalized but not rejected."""
    text = "Line1\r\nLine2\rLine3"
    result = validate_transcript(text)
    assert "\r" not in result
    assert "\n" in result
