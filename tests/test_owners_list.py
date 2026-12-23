from meeting_notes.owners import owners_list
from meeting_notes.models import MeetingNotes


def test_owners_list_unique_sorted():
    n = MeetingNotes(action_items=[{"task": "a", "owner": "priya"}, {"task": "b"}, {"task": "c", "owner": "Alex"}, {"task": "d", "owner": "Alex"}])
    assert owners_list(n) == ["Alex", "priya", "Unassigned"]


def test_owners_list_empty():
    n = MeetingNotes()
    assert owners_list(n) == []


def test_owners_list_all_unassigned():
    n = MeetingNotes(action_items=[{"task": "a"}, {"task": "b"}])
    assert owners_list(n) == ["Unassigned"]
