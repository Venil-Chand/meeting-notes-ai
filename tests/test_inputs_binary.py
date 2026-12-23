import pytest
from meeting_notes.inputs import validate_transcript


def test_validate_transcript_with_nul_raises_error():
    """Test that a NUL character in the text raises ValueError with 'binary'."""
    with pytest.raises(ValueError) as exc_info:
        validate_transcript("Alex: hi\x00there")
    
    assert "binary" in str(exc_info.value).lower()


def test_validate_transcript_with_normal_newlines_passes():
    """Test that normal newlines and tabs are allowed."""
    result = validate_transcript("Alex: hi\tthere\nPriya: ok")
    assert result == "Alex: hi\tthere\nPriya: ok"


def test_validate_transcript_with_mixed_line_endings_passes():
    """Test that mixed line endings (CRLF, CR) are normalised and accepted."""
    text = "Line1\r\nLine2\rLine3"
    result = validate_transcript(text)
    assert "\r" not in result
    assert "\r\n" not in result
