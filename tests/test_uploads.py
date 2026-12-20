import pytest
from meeting_notes.uploads import decode_transcript

def test_decode_transcript():
    assert decode_transcript("Alex: Hi\r\nPriya: Hello".encode()) == "Alex: Hi\nPriya: Hello"
    assert decode_transcript("﻿María: ¿Listo?".encode("utf-8")) == "María: ¿Listo?"
    for bad in (b"\xff\xfe\x00A", b"", b"  \n "):
        with pytest.raises(ValueError):
            decode_transcript(bad)
