from meeting_notes.models import ActionItem


def test_deadline_none_becomes_not_specified():
    ai = ActionItem(task="a", deadline=None)
    assert ai.deadline == "Not specified"


def test_deadline_blank_string_becomes_not_specified():
    ai = ActionItem(task="a", deadline="")
    assert ai.deadline == "Not specified"


def test_deadline_whitespace_only_becomes_not_specified():
    ai = ActionItem(task="a", deadline="   ")
    assert ai.deadline == "Not specified"


def test_deadline_with_spaces_is_stripped():
    ai = ActionItem(task="a", deadline=" Friday ")
    assert ai.deadline == "Friday"
