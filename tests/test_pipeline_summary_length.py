import pytest
from meeting_notes.pipeline import clean_notes
from meeting_notes.models import MeetingNotes


def test_clean_notes_trims_summary_to_five_sentences():
    """clean_notes keeps only the first five sentences of the summary."""
    notes = MeetingNotes(summary="One. Two. Three. Four. Five. Six. Seven.")
    result = clean_notes(notes, "")
    assert result.summary == "One. Two. Three. Four. Five."


def test_clean_notes_keeps_all_sentences_if_fewer_than_five():
    """clean_notes keeps all sentences if there are fewer than five."""
    notes = MeetingNotes(summary="One. Two.")
    result = clean_notes(notes, "")
    assert result.summary == "One. Two."


def test_clean_notes_handles_single_sentence():
    """clean_notes handles a single sentence correctly."""
    notes = MeetingNotes(summary="Just one sentence.")
    result = clean_notes(notes, "")
    assert result.summary == "Just one sentence."
