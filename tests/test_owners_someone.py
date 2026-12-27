
from meeting_notes.owners import clean_owners
from meeting_notes.models import MeetingNotes


def test_clean_owners_someone_without_owner():
    t = "Zoe: Someone should update the help page too.\nNora: We need to book a room.\nBen: I'll fix the printer.\nAna: Then I'll publish the page on Thursday."
    n = MeetingNotes(action_items=[{"task": "Update the help page", "quote": "Someone should update the help page too."}, {"task": "Book a room", "quote": "We need to book a room."},
                                   {"task": "Fix the printer", "quote": "I'll fix the printer."}, {"task": "Publish the page", "quote": "Then I'll publish the page on Thursday."}])
    assert [a.owner for a in clean_owners(n, t).action_items] == ["Unassigned", "Unassigned", "Ben", "Ana"]


def test_clean_owners_i_with_sure():
    t = "Zoe: Sure, I'll update the help page.\nNora: We need to book a room."
    n = MeetingNotes(action_items=[{"task": "Update the help page", "quote": "Sure, I'll update the help page."}])
    assert [a.owner for a in clean_owners(n, t).action_items] == ["Zoe"]


def test_clean_owners_i_with_then():
    t = "Zoe: Then I'll fix the printer.\nNora: We need to book a room."
    n = MeetingNotes(action_items=[{"task": "Fix the printer", "quote": "Then I'll fix the printer."}])
    assert [a.owner for a in clean_owners(n, t).action_items] == ["Zoe"]


def test_clean_owners_i_with_can():
    t = "Zoe: I can do this.\nNora: We need to book a room."
    n = MeetingNotes(action_items=[{"task": "Do this", "quote": "I can do this."}])
    assert [a.owner for a in clean_owners(n, t).action_items] == ["Zoe"]
