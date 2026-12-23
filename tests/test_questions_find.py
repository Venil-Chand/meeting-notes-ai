import pytest
from meeting_notes.questions import find_questions


def test_find_questions_basic():
    """Test finding questions with speakers in a multi-speaker transcript."""
    t = 'Alex: Should we move the launch? I think so.\nPriya: "Who owns the budget review?"\nSam: Fine.'
    assert find_questions(t) == [("Alex", "Should we move the launch?"), ("Priya", "Who owns the budget review?")]


def test_find_questions_empty():
    """Test that empty transcript returns empty list."""
    assert find_questions("") == []


def test_find_questions_no_questions():
    """Test transcript with no questions returns empty list."""
    t = 'Alex: We are good.\nPriya: I agree.'
    assert find_questions(t) == []
