from meeting_notes.pipeline import clean_notes
from meeting_notes.models import MeetingNotes


def test_clean_notes_removes_deadline_from_task_when_not_specified():
    """Test that a deadline at the end of task text is moved to item.deadline when it is 'Not specified'."""
    item = {"task": "Check the pricing page by Friday", "owner": "Priya", "quote": "I'll check the pricing page by Friday."}
    transcript = "Priya: I'll check the pricing page by Friday."
    
    notes = MeetingNotes(action_items=[item])
    cleaned_notes = clean_notes(notes, transcript)
    
    assert len(cleaned_notes.action_items) == 1
    task, deadline = cleaned_notes.action_items[0].task, cleaned_notes.action_items[0].deadline
    assert task == "Check the pricing page"
    assert deadline == "Friday"


def test_clean_notes_removes_deadline_from_task_when_same():
    """Test that a deadline at the end of task text is removed when item.deadline already matches."""
    item = {"task": "Send the slides by next Monday", "owner": "Sam", "deadline": "next Monday", "quote": "I'll send the slides by next Monday."}
    transcript = "Sam: I'll send the slides by next Monday."
    
    notes = MeetingNotes(action_items=[item])
    cleaned_notes = clean_notes(notes, transcript)
    
    assert len(cleaned_notes.action_items) == 1
    task, deadline = cleaned_notes.action_items[0].task, cleaned_notes.action_items[0].deadline
    assert task == "Send the slides"
    assert deadline == "next Monday"


def test_clean_notes_keeps_deadline_when_different():
    """Test that a deadline at the end of task text is kept when item.deadline is different."""
    item = {"task": "Print the plan by Friday", "owner": "Sam", "deadline": "Thursday", "quote": "I'll print the plan by Thursday."}
    transcript = "Sam: I'll print the plan by Thursday."
    
    notes = MeetingNotes(action_items=[item])
    cleaned_notes = clean_notes(notes, transcript)
    
    assert len(cleaned_notes.action_items) == 1
    task, deadline = cleaned_notes.action_items[0].task, cleaned_notes.action_items[0].deadline
    assert task == "Print the plan by Friday"
    assert deadline == "Thursday"
