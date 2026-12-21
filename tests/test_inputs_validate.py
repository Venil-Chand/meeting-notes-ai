import pytest
from meeting_notes.inputs import validate_transcript


def test_validate_transcript_normalizes_line_endings():
    assert validate_transcript("  Alex: Hi\r\nPriya: Hello  \n") == "Alex: Hi\nPriya: Hello"


def test_validate_transcript_preserves_inner_newlines():
    assert validate_transcript("Alex: one\n\nPriya: two") == "Alex: one\n\nPriya: two"


def test_validate_transcript_rejects_empty_string():
    with pytest.raises(ValueError, match="Paste or upload a transcript first."):
        validate_transcript("")


def test_validate_transcript_rejects_whitespace_only():
    with pytest.raises(ValueError, match="Paste or upload a transcript first."):
        validate_transcript("   \n ")
