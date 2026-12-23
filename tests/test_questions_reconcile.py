import pytest
from meeting_notes.questions import reconcile_questions
from meeting_notes.models import MeetingNotes


def test_reconcile_removes_answered_question():
    """Test that questions answered later are removed from open_questions."""
    t = "Alex: Should we move the launch?\nPriya: Yes, let's move it to May.\nSam: Who owns the budget review?"
    notes = MeetingNotes(open_questions=[{"text": "Should we move the launch?", "quote": "Should we move the launch?"}])
    out = reconcile_questions(notes, t)
    
    assert [q.text for q in out.open_questions] == ["Who owns the budget review?"]


def test_reconcile_idempotent():
    """Test that reconciling twice produces the same result."""
    t = "Alex: Should we move the launch?\nPriya: Yes, let's move it to May.\nSam: Who owns the budget review?"
    notes = MeetingNotes(open_questions=[{"text": "Should we move the launch?", "quote": "Should we move the launch?"}])
    out1 = reconcile_questions(notes, t)
    out2 = reconcile_questions(out1, t)
    
    assert [q.text for q in out2.open_questions] == ["Who owns the budget review?"]


def test_reconcile_keeps_unanswered_question():
    """Test that unanswered questions remain in open_questions."""
    t = "Alex: Who owns the budget review?\nSam: I don't know yet."
    notes = MeetingNotes(open_questions=[{"text": "Who owns the budget review?", "quote": "Who owns the budget review?"}])
    out = reconcile_questions(notes, t)
    
    assert [q.text for q in out.open_questions] == ["Who owns the budget review?"]
