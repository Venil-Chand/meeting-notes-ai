import pytest
from meeting_notes.inputs import decode_upload


def test_decode_upload_normal():
    data = "Alex: Hi\r\nPriya: Hello\r\n".encode()
    result = decode_upload(data)
    assert result == "Alex: Hi\nPriya: Hello\n"


def test_decode_upload_with_bom():
    bom_text = "María: ¿Listo?"
    data = bom_text.encode('utf-8-sig')
    result = decode_upload(data)
    assert result == bom_text


def test_decode_upload_invalid_utf8():
    invalid_data = b"\xff\xfe\x00A\x00"
    with pytest.raises(ValueError) as exc_info:
        decode_upload(invalid_data)
    assert "UTF-8" in str(exc_info.value)
