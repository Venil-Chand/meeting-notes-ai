from meeting_notes.deadlines import clean_deadlines
from meeting_notes.models import MeetingNotes


def test_clean_deadlines_simple():
    t = "Priya: I'll check the pricing page by Friday.\nSam: I'll send the slides by Monday.\nAlex: Can we make it Tuesday instead?"
    n = MeetingNotes(action_items=[{"task": "Check the pricing page", "owner": "Priya", "deadline": "by friday", "quote": "I'll check the pricing page by Friday."},
                                   {"task": "Send the slides", "owner": "Sam", "deadline": "Monday", "quote": "I'll send the slides by Monday."}])
    assert [a.deadline for a in clean_deadlines(n, t).action_items] == ["Friday", "Tuesday"]


def test_clean_deadlines_no_change():
    t = "Priya: I'll check the pricing page by Friday.\nSam: I'll send the slides by Monday."
    n = MeetingNotes(action_items=[{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "I'll check the pricing page by Friday."}])
    assert [a.deadline for a in clean_deadlines(n, t).action_items] == ["Friday"]


def test_clean_deadlines_none():
    n = MeetingNotes(action_items=[{"task": "Check the pricing page", "owner": "Priya", "deadline": None, "quote": ""}])
    result = clean_deadlines(n, "")
    assert result.action_items[0].deadline == "Not specified"
