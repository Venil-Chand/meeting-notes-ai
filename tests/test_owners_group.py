from meeting_notes.models import MeetingNotes
from meeting_notes.owners import clean_owners, is_group_promise


def test_is_group_priya_shah():
    t = "Alex: The client liked the demo.\nPriya Shah: Great. We'll send the recap to the client by Friday.\nAlex: I'll book the next call. And we will print the banner."
    assert is_group_promise("Priya", "We'll send the recap to the client by Friday.", t), "Priya Shah said this for the whole group"


def test_is_group_alex_and():
    t = "Alex: The client liked the demo.\nPriya Shah: Great. We'll send the recap to the client by Friday.\nAlex: I'll book the next call. And we will print the banner."
    assert is_group_promise("Alex", "And we will print the banner.", t), "one opening word may stand in front of we will"


def test_is_group_alex_false():
    t = "Alex: The client liked the demo.\nPriya Shah: Great. We'll send the recap to the client by Friday.\nAlex: I'll book the next call. And we will print the banner."
    assert not is_group_promise("Alex", "We'll send the recap to the client by Friday.", t), "Alex did not say this"


def test_is_group_other_cases():
    t = "Alex: The client liked the demo.\nPriya Shah: Great. We'll send the recap to the client by Friday.\nAlex: I'll book the next call. And we will print the banner."
    assert not is_group_promise("Alex", "I'll book the next call.", t) and not is_group_promise("Priya Shah", "", t)
