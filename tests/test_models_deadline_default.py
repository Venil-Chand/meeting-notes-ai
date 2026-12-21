import pytest
from meeting_notes.models import ActionItem


def test_deadline_none_becomes_not_specified():
    item = ActionItem(task="a", deadline=None)
    assert item.deadline == "Not specified"


def test_deadline_blank_string_becomes_not_specified():
    item = ActionItem(task="a", deadline="")
    assert item.deadline == "Not specified"


def test_deadline_whitespace_only_becomes_not_specified():
    item = ActionItem(task="a", deadline="   ")
    assert item.deadline == "Not specified"


def test_deadline_valid_date_is_stripped():
    item = ActionItem(task="a", deadline=" Friday ")
    assert item.deadline == "Friday"
