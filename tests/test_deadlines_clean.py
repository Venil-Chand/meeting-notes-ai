from meeting_notes.deadlines import clean_deadlines
from meeting_notes.models import MeetingNotes


def test_clean_deadlines_basic():
    t = "Priya: I'll check the pricing page by Friday.\nSam: I'll send the slides by Monday.\nAlex: Can we make it Tuesday instead?"
    n = MeetingNotes(action_items=[{"task": "Check the pricing page", "owner": "Priya", "deadline": "by friday", "quote": "I'll check the pricing page by Friday."},
                                   {"task": "Send the slides", "owner": "Sam", "deadline": "Monday", "quote": "I'll send the slides by Monday."}])
    result = clean_deadlines(n, t)
    assert [a.deadline for a in result.action_items] == ["Friday", "Tuesday"]


def test_clean_deadlines_not_specified():
    t = "Priya: I'll check the pricing page by Friday.\nSam: I'll send the slides by Monday."
    n = MeetingNotes(action_items=[{"task": "Check the pricing page", "owner": "Priya", "deadline": "by friday", "quote": "I'll check the pricing page by Friday."},
                                   {"task": "Send the slides", "owner": "Sam", "deadline": "  ", "quote": ""}])
    result = clean_deadlines(n, t)
    assert result.action_items[1].deadline == "Not specified"


def test_clean_deadlines_empty_transcript():
    n = MeetingNotes(action_items=[{"task": "Task 1", "owner": "A", "deadline": "Friday"}])
    result = clean_deadlines(n, "")
    assert result.action_items[0].deadline == "Friday"
