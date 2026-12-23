import pytest

from meeting_notes.chunking import merge_notes
from meeting_notes.models import MeetingNotes


def test_merge_two_parts():
    """Test merging two non-empty parts."""
    a = MeetingNotes(summary="Part one.", action_items=[{"task": "Check the pricing page", "owner": "Priya"}], decisions=[{"text": "Keep the logo"}])
    b = MeetingNotes(summary="Part two.", action_items=[{"task": "Check the pricing page.", "owner": "Priya", "deadline": "Friday"}],
                     decisions=[{"text": "keep the logo"}], open_questions=[{"text": "Who owns QA?"}])
    m = merge_notes([a, b])
    
    assert m.summary == "Part one. Part two."
    assert [d.text for d in m.decisions] == ["Keep the logo"]
    assert [q.text for q in m.open_questions] == ["Who owns QA?"]
    assert len(m.action_items) == 1


def test_merge_empty_parts():
    """Test merging empty parts returns empty MeetingNotes."""
    a = MeetingNotes()
    b = MeetingNotes()
    m = merge_notes([a, b])
    
    assert m.summary == ""
    assert m.decisions == []
    assert m.action_items == []
    assert m.open_questions == []


def test_merge_empty_list():
    """Test merging an empty list returns empty MeetingNotes."""
    m = merge_notes([])
    
    assert m == MeetingNotes()
