from meeting_notes.questions import find_questions


def test_find_questions_basic():
    t = 'Alex: Should we move the launch? I think so.\nPriya: "Who owns the budget review?"\nSam: Fine.'
    assert find_questions(t) == [("Alex", "Should we move the launch?"), ("Priya", "Who owns the budget review?")]


def test_find_questions_empty():
    assert find_questions("") == []


def test_find_questions_no_questions():
    t = 'Alex: We are done.\nPriya: Great job.'
    assert find_questions(t) == []
