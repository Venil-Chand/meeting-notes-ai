import pytest
from meeting_notes.uploads import decode_transcript


def test_decode_crlf():
    assert decode_transcript("Alex: Hi\r\nPriya: Hello".encode()) == "Alex: Hi\nPriya: Hello"


def test_decode_bom():
    assert decode_transcript("María: ¿Listo?".encode("utf-8")) == "María: ¿Listo?"


def test_decode_empty_bytes():
    with pytest.raises(ValueError):
        decode_transcript(b"")


def test_decode_whitespace_only():
    with pytest.raises(ValueError):
        decode_transcript(b"  \n ")


def test_decode_invalid_utf8():
    with pytest.raises(ValueError):
        decode_transcript(b"\xff\xfe\x00A")
