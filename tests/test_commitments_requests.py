import pytest

from meeting_notes.commitments import find_accepted_requests


def test_find_accepted_requests_basic():
    t = "Alex: Sam, can you update the FAQ?\nSam: Sure, will do.\nAlex: Priya, could you book a room?\nPriya: Sorry, I can't this week."
    result = find_accepted_requests(t)
    assert len(result) == 1
    assert result[0] == {"task": "Update the FAQ", "owner": "Sam", "quote": "Sam, can you update the FAQ?"}


def test_find_accepted_requests_no_accept():
    t = "Alex: Sam, can you help?"
    result = find_accepted_requests(t)
    assert result == []


def test_find_accepted_requests_declined():
    t = "Alex: Priya, could you book a room?\nPriya: Sorry, I can't this week."
    result = find_accepted_requests(t)
    assert result == []
