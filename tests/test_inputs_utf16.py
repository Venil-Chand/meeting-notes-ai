import pytest
from meeting_notes.inputs import decode_upload


def test_decode_upload_utf16_le():
    data = b'\xff\xfe' + 'Alex: hi'.encode('utf-16-le')
    with pytest.raises(ValueError) as exc_info:
        decode_upload(data)
    assert "UTF-16" in str(exc_info.value) and "UTF-8" in str(exc_info.value)


def test_decode_upload_utf16_be():
    data = b'\xfe\xff' + 'Alex: hi'.encode('utf-16-be')
    with pytest.raises(ValueError) as exc_info:
        decode_upload(data)
    assert "UTF-16" in str(exc_info.value) and "UTF-8" in str(exc_info.value)


def test_decode_upload_utf8():
    data = 'Alex: hi'.encode('utf-8')
    result = decode_upload(data)
    assert result == 'Alex: hi'
