from meeting_notes.deadlines import clean_deadlines
from meeting_notes.models import MeetingNotes


def test_clean_deadlines_simple():
    t = "Priya: I'll check the pricing page by Friday.\nSam: I'll send the slides by Monday.\nAlex: Can we make it Tuesday instead?"
    n = MeetingNotes(action_items=[{"task": "Check the pricing page", "owner": "Priya", "deadline": "by friday", "quote": "I'll check the pricing page by Friday."},
                                   {"task": "Send the slides", "owner": "Sam", "deadline": "Monday", "quote": "I'll send the slides by Monday."}])
    result = clean_deadlines(n, t)
    assert [a.deadline for a in result.action_items] == ["Friday", "Tuesday"]


def test_clean_deadlines_no_transcript():
    n = MeetingNotes(action_items=[{"task": "Task 1", "owner": "A", "deadline": "Friday"}])
    result = clean_deadlines(n, "")
    assert [a.deadline for a in result.action_items] == ["Friday"]


def test_clean_deadlines_empty_notes():
    n = MeetingNotes(action_items=[])
    result = clean_deadlines(n, "Some transcript")
    assert len(result.action_items) == 0
