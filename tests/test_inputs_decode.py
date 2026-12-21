import pytest
from meeting_notes.inputs import decode_upload


def test_decode_upload_windows_line_endings():
    data = "Alex: Hi\r\nPriya: Hello\r\n".encode()
    result = decode_upload(data)
    assert result == "Alex: Hi\nPriya: Hello\n"


def test_decode_upload_bom_with_unicode():
    bom_text = "\ufeffMaría: ¿Listo?"
    data = bom_text.encode("utf-8")
    result = decode_upload(data)
    assert result == "María: ¿Listo?"


def test_decode_upload_invalid_utf8_raises_value_error():
    invalid_bytes = b"\xff\xfe\x00A\x00"
    with pytest.raises(ValueError) as exc_info:
        decode_upload(invalid_bytes)
    assert "UTF-8" in str(exc_info.value)


def test_decode_upload_empty_input():
    result = decode_upload(b"")
    assert result == ""
