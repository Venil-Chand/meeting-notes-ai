
from meeting_notes.questions import open_questions_in


def test_open_questions_basic():
    t = "Alex: Can everyone hear me?\nAlex: Should we move the launch?\nPriya: Yes, let's move it to May.\nSam: Who owns the budget review?"
    result = [(q.text, q.quote) for q in open_questions_in(t)]
    assert result == [("Who owns the budget review?", "Who owns the budget review?")]


def test_open_questions_all_answered():
    t = "Alex: Should we move the launch?\nPriya: Yes, let's move it to May."
    result = [(q.text, q.quote) for q in open_questions_in(t)]
    assert result == []


def test_open_questions_no_questions():
    t = "Alex: Let's start.\nPriya: Great!"
    result = [(q.text, q.quote) for q in open_questions_in(t)]
    assert result == []


def test_open_questions_small_talk_excluded():
    t = "Alex: Can everyone hear me?\nPriya: Yes."
    result = [(q.text, q.quote) for q in open_questions_in(t)]
    assert result == []
