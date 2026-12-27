import pytest
from meeting_notes.inputs import decode_upload


def test_decode_normal_transcript():
    """Test decoding a normal transcript with Windows line endings."""
    data = "Alex: Hi\r\nPriya: Hello\r\n".encode()
    result = decode_upload(data)
    assert result == "Alex: Hi\nPriya: Hello\n"


def test_decode_with_bom():
    """Test decoding a file that starts with a UTF-8 BOM."""
    text_with_bom = "María: ¿Listo?"
    data = text_with_bom.encode('utf-8-sig')
    result = decode_upload(data)
    assert result == "María: ¿Listo?"


def test_decode_invalid_utf8_raises():
    """Test that invalid UTF-8 bytes raise a ValueError containing 'UTF-8'."""
    data = b"\xff\xfe\x00A\x00"
    with pytest.raises(ValueError) as exc_info:
        decode_upload(data)
    assert "UTF-8" in str(exc_info.value)
