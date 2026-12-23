import pytest
from meeting_notes.pipeline import clean_notes
from meeting_notes.models import MeetingNotes


def test_clean_notes_removes_deadline_from_task_when_not_specified():
    """Test that a deadline at the end of task text is moved to item.deadline when it is 'Not specified'."""
    item = {"task": "Check the pricing page by Friday", "owner": "Priya", "quote": "I'll check the pricing page by Friday."}
    transcript = "Priya: I'll check the pricing page by Friday."
    
    notes = MeetingNotes(action_items=[item])
    result = clean_notes(notes, transcript)
    
    assert (result.action_items[0].task, result.action_items[0].deadline) == ("Check the pricing page", "Friday")


def test_clean_notes_removes_deadline_from_task_when_already_set():
    """Test that a deadline at the end of task text is removed when item.deadline already matches."""
    item = {"task": "Send the slides by next Monday", "owner": "Sam", "deadline": "next Monday", "quote": "I'll send the slides by next Monday."}
    transcript = "Sam: I'll send the slides by next Monday."
    
    notes = MeetingNotes(action_items=[item])
    result = clean_notes(notes, transcript)
    
    assert (result.action_items[0].task, result.action_items[0].deadline) == ("Send the slides", "next Monday")


def test_clean_notes_keeps_different_deadline_in_text():
    """Test that if item.deadline differs from text deadline, only the text deadline is kept."""
    item = {"task": "Print the plan by Friday", "owner": "Sam", "deadline": "Thursday", "quote": "I'll print the plan by Thursday."}
    transcript = "Sam: I'll print the plan by Thursday."
    
    notes = MeetingNotes(action_items=[item])
    result = clean_notes(notes, transcript)
    
    # The text deadline should be kept as-is since it differs from item.deadline
    assert result.action_items[0].task == "Print the plan by Friday"
    assert result.action_items[0].deadline == "Thursday"
