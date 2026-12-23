from meeting_notes.models import ActionItem


def test_deadline_none():
    item = ActionItem(task="a", deadline=None)
    assert item.deadline == "Not specified"


def test_deadline_blank():
    item = ActionItem(task="a", deadline="")
    assert item.deadline == "Not specified"


def test_deadline_whitespace():
    item = ActionItem(task="a", deadline="   ")
    assert item.deadline == "Not specified"


def test_deadline_valid():
    item = ActionItem(task="a", deadline="Friday")
    assert item.deadline == "Friday"


def test_deadline_with_spaces():
    item = ActionItem(task="a", deadline=" Friday ")
    assert item.deadline == "Friday"
