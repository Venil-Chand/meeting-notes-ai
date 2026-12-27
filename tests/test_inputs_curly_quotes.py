import pytest
from meeting_notes.inputs import validate_transcript


def test_validate_transcript_curly_apostrophes():
    """Curly apostrophes are converted to straight ones."""
    got = validate_transcript("Priya: I\u2019ll book the \u201cblue\u201d room.\r\nSam: The \u2018old\u2019 plan.")
    assert got == 'Priya: I\'ll book the "blue" room.\nSam: The \'old\' plan.', ascii(got)


def test_validate_transcript_preserves_other_chars():
    """Other characters, including accented ones, stay as they are."""
    same = "Zo\u00eb: The caf\u00e9 \u2013 at 5 o'clock."
    assert validate_transcript(same) == same, ascii(validate_transcript(same))


def test_validate_transcript_blank_text():
    """Blank text still raises ValueError."""
    with pytest.raises(ValueError) as exc_info:
        validate_transcript("   ")
    assert "Paste or upload a transcript first." in str(exc_info.value)
