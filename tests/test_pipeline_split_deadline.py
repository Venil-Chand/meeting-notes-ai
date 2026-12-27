from meeting_notes.pipeline import clean_notes
from meeting_notes.models import MeetingNotes


def test_clean_notes_removes_deadline_from_task_when_not_specified():
    item = {"task": "Check the pricing page by Friday", "owner": "Priya", "quote": "I'll check the pricing page by Friday."}
    transcript = "Priya: I'll check the pricing page by Friday."
    result = [(a.task, a.deadline) for a in clean_notes(MeetingNotes(action_items=[item]), transcript).action_items]
    assert result == [("Check the pricing page", "Friday")]


def test_clean_notes_removes_deadline_from_task_when_already_set():
    item = {"task": "Send the slides by next Monday", "owner": "Sam", "deadline": "next Monday", "quote": "I'll send the slides by next Monday."}
    transcript = "Sam: I'll send the slides by next Monday."
    result = [(a.task, a.deadline) for a in clean_notes(MeetingNotes(action_items=[item]), transcript).action_items]
    assert result == [("Send the slides", "next Monday")]


def test_clean_notes_keeps_different_deadline_in_text():
    item = {"task": "Print the plan by Friday", "owner": "Sam", "deadline": "Thursday", "quote": "I'll print the plan by Thursday."}
    transcript = "Sam: I'll print the plan by Thursday."
    result = [(a.task, a.deadline) for a in clean_notes(MeetingNotes(action_items=[item]), transcript).action_items]
    assert result[0][1] == "Thursday"
