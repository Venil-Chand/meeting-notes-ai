from meeting_notes.owners import clean_owners
from meeting_notes.models import MeetingNotes


def test_t0128_06():
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday."
    n = MeetingNotes(action_items=[{"task": "Check the pricing page", "owner": "I", "quote": "I'll check the pricing page by Friday."},
                                   {"task": "Book a room", "owner": "alex", "quote": ""}])
    result = clean_owners(n, t)
    assert [a.owner for a in result.action_items] == ["Priya", "Alex"]
    assert n.action_items[0].owner == "I"


def test_clean_owners_resolves_unknown_name():
    t = "Alex: Let's do this.\nBob: I agree."
    n = MeetingNotes(action_items=[{"task": "Do something", "owner": "bob", "quote": ""}])
    result = clean_owners(n, t)
    assert result.action_items[0].owner == "Bob"


def test_clean_owners_resolves_myself():
    t = "Priya: I'll handle it."
    n = MeetingNotes(action_items=[{"task": "Handle it", "owner": "me", "quote": "I'll handle it"}])
    result = clean_owners(n, t)
    assert result.action_items[0].owner == "Priya"
