import pytest
from meeting_notes.deadlines import split_deadline


def test_split_deadline_by_friday():
    assert split_deadline("Check the pricing page by Friday") == ("Check the pricing page", "Friday")


def test_split_deadline_by_next_monday():
    assert split_deadline("Send the slides by next Monday") == ("Send the slides", "next Monday")


def test_split_deadline_today():
    assert split_deadline("Finish the error messages today") == ("Finish the error messages", "today")


def test_split_deadline_on_thursday():
    assert split_deadline("Publish the page on Thursday.") == ("Publish the page", "Thursday")
