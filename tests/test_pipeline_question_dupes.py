import pytest
from meeting_notes.pipeline import clean_notes
from meeting_notes.models import MeetingNotes


def test_clean_notes_no_duplicate_same_proposal():
    """Test that adding 'Undecided: Redesign the website' is skipped if 'Should we redesign the website?' exists."""
    n = MeetingNotes(
        decisions=[{"text": "Redesign the website", "quote": "Maybe we should redesign the website."}],
        open_questions=[{"text": "Should we redesign the website?", "quote": ""}]
    )
    result = clean_notes(n, "")
    assert [q.text for q in result.open_questions] == ["Should we redesign the website?"]


def test_clean_notes_adds_undecided_different_proposal():
    """Test that 'Undecided: Move the launch' is added when no existing question shares 2+ key words."""
    m = MeetingNotes(
        decisions=[{"text": "Move the launch", "quote": "What if we moved the launch?"}],
        open_questions=[{"text": "Who owns QA?", "quote": ""}]
    )
    result = clean_notes(m, "")
    assert [q.text for q in result.open_questions] == ["Who owns QA?", "Undecided: Move the launch"]


def test_clean_notes_no_duplicate_different_proposal():
    """Test that adding 'Undecided: Redesign the website' is skipped if 'Should we redesign the website?' exists."""
    n = MeetingNotes(
        decisions=[{"text": "Redesign the website", "quote": "Maybe we should redesign the website."}],
        open_questions=[{"text": "Should we redesign the website?", "quote": ""}]
    )
    result = clean_notes(n, "")
    assert [q.text for q in result.open_questions] == ["Should we redesign the website?"]
