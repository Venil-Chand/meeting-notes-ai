

from meeting_notes.owners import clean_owners
from meeting_notes.models import MeetingNotes


def test_clean_owners_simple():
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday."
    n = MeetingNotes(action_items=[{"task": "Check the pricing page", "owner": "I", "quote": "I'll check the pricing page by Friday."},
                                   {"task": "Book a room", "owner": "alex", "quote": ""}])
    result = clean_owners(n, t)
    assert [a.owner for a in result.action_items] == ["Priya", "Alex"]
    assert n.action_items[0].owner == "I"


def test_clean_owners_unassigned():
    t = "Alex: Let's discuss this.\nBob: I don't know."
    n = MeetingNotes(action_items=[{"task": "Discuss", "owner": "Unassigned", "quote": ""}])
    result = clean_owners(n, t)
    assert [a.owner for a in result.action_items] == ["Unassigned"]


def test_clean_owners_unknown_name():
    t = "Alex: Hello.\nCharlie: Hi."
    n = MeetingNotes(action_items=[{"task": "Say hi", "owner": "Charlie", "quote": ""}])
    result = clean_owners(n, t)
    assert [a.owner for a in result.action_items] == ["Charlie"]
