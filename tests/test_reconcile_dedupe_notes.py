import pytest

from meeting_notes.models import Decision, MeetingNotes, OpenQuestion
from meeting_notes.reconcile import dedupe_notes


def test_dedupe_decisions():
    """Test that duplicate decisions are removed."""
    notes = MeetingNotes(
        decisions=[
            {"text": "Launch on Tuesday"},
            {"text": "launch on tuesday."},
            {"text": "Keep the logo"}
        ],
        open_questions=[]
    )
    
    result = dedupe_notes(notes)
    
    assert len(result.decisions) == 2
    assert [d.text for d in result.decisions] == ["Launch on Tuesday", "Keep the logo"]


def test_dedupe_open_questions():
    """Test that duplicate open questions are removed."""
    notes = MeetingNotes(
        decisions=[],
        open_questions=[
            {"text": "Who owns QA?"},
            {"text": "who owns  QA"}
        ]
    )
    
    result = dedupe_notes(notes)
    
    assert len(result.open_questions) == 1
    assert [q.text for q in result.open_questions] == ["Who owns QA?"]


def test_dedupe_both():
    """Test that both decisions and open questions are deduplicated."""
    notes = MeetingNotes(
        decisions=[
            {"text": "Launch on Tuesday"},
            {"text": "launch on tuesday."},
            {"text": "Keep the logo"}
        ],
        open_questions=[
            {"text": "Who owns QA?"},
            {"text": "who owns  QA"}
        ]
    )
    
    result = dedupe_notes(notes)
    
    assert len(result.decisions) == 2
    assert [d.text for d in result.decisions] == ["Launch on Tuesday", "Keep the logo"]
    assert len(result.open_questions) == 1
    assert [q.text for q in result.open_questions] == ["Who owns QA?"]


def test_dedupe_no_duplicates():
    """Test that notes without duplicates are unchanged."""
    notes = MeetingNotes(
        decisions=[
            {"text": "Launch on Tuesday"},
            {"text": "Keep the logo"}
        ],
        open_questions=[
            {"text": "Who owns QA?"}
        ]
    )
    
    result = dedupe_notes(notes)
    
    assert len(result.decisions) == 2
    assert [d.text for d in result.decisions] == ["Launch on Tuesday", "Keep the logo"]
    assert len(result.open_questions) == 1
    assert [q.text for q in result.open_questions] == ["Who owns QA?"]


def test_dedupe_empty_lists():
    """Test that empty lists are handled correctly."""
    notes = MeetingNotes(
        decisions=[],
        open_questions=[]
    )
    
    result = dedupe_notes(notes)
    
    assert len(result.decisions) == 0
    assert len(result.open_questions) == 0


def test_dedupe_preserves_other_fields():
    """Test that other fields in MeetingNotes are preserved."""
    notes = MeetingNotes(
        summary="Test meeting",
        decisions=[{"text": "Launch on Tuesday"}],
        action_items=[],
        open_questions=[{"text": "Who owns QA?"}],
        not_decided=[],
        warnings=[]
    )
    
    result = dedupe_notes(notes)
    
    assert result.summary == "Test meeting"
    assert len(result.action_items) == 0
    assert len(result.not_decided) == 0
    assert len(result.warnings) == 0
