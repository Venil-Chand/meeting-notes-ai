import pytest
from meeting_notes.quotes import strip_speaker_label, quote_in_transcript


def test_strip_speaker_label_removes_simple_label():
    assert strip_speaker_label("Priya: I'll check it.") == "I'll check it."


def test_strip_speaker_label_no_label():
    assert strip_speaker_label("No label here") == "No label here"


def test_strip_speaker_label_note_label():
    assert strip_speaker_label("Note: 10:30 start") == "10:30 start"


def test_quote_in_transcript_with_label():
    transcript = "Priya: I'll check the pricing page by Friday."
    quote = "Priya: I'll check the pricing page"
    assert quote_in_transcript(quote, transcript) is True
