import pytest
from meeting_notes.inputs import validate_transcript


def test_validate_transcript_normalises_line_endings():
    assert validate_transcript("  Alex: Hi\r\nPriya: Hello  \n") == "Alex: Hi\nPriya: Hello"


def test_validate_transcript_preserves_internal_newlines():
    assert validate_transcript("Alex: one\n\nPriya: two") == "Alex: one\n\nPriya: two"


@pytest.mark.parametrize("bad", ["", "   \n "])
def test_validate_transcript_raises_on_blank(bad):
    with pytest.raises(ValueError, match="Paste or upload a transcript first."):
        validate_transcript(bad)
