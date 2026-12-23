import pytest
from meeting_notes.questions import open_questions_in


def test_open_questions_simple():
    t = "Alex: Can everyone hear me?\nAlex: Should we move the launch?\nPriya: Yes, let's move it to May.\nSam: Who owns the budget review?"
    result = [(q.text, q.quote) for q in open_questions_in(t)]
    assert result == [("Who owns the budget review?", "Who owns the budget review?")]


def test_open_questions_empty():
    t = ""
    result = [(q.text, q.quote) for q in open_questions_in(t)]
    assert result == []


def test_open_questions_all_answered():
    t = "Alex: Should we move?\nPriya: Yes, let's go."
    result = [(q.text, q.quote) for q in open_questions_in(t)]
    assert result == []
