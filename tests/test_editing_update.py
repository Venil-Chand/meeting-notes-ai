import pytest
from meeting_notes.editing import update_action_item
from meeting_notes.models import MeetingNotes


def test_update_action_item_changes_task_owner_deadline():
    """Test that updating an action item changes task, owner, and deadline while keeping quote."""
    n = MeetingNotes(action_items=[{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "q"}])
    m = update_action_item(n, 0, "Check the FAQ page", "  ", "")
    
    assert (m.action_items[0].task, m.action_items[0].owner, m.action_items[0].deadline, m.action_items[0].quote) == ("Check the FAQ page", "Unassigned", "Not specified", "q")
    assert n.action_items[0].task == "Check the pricing page"


def test_update_action_item_blank_task_raises_value_error():
    """Test that updating with a blank task raises ValueError."""
    n = MeetingNotes(action_items=[{"task": "Original task", "owner": "Priya", "deadline": "Friday", "quote": "q"}])
    
    with pytest.raises(ValueError) as exc_info:
        update_action_item(n, 0, "  ", "Priya", "Friday")
    
    assert str(exc_info.value) == "Task 1 cannot be empty."


def test_update_action_item_preserves_other_items():
    """Test that updating one action item doesn't affect others."""
    n = MeetingNotes(action_items=[
        {"task": "First task", "owner": "Alice", "deadline": "Monday", "quote": "q1"},
        {"task": "Second task", "owner": "Bob", "deadline": "Tuesday", "quote": "q2"}
    ])
    
    m = update_action_item(n, 0, "New first task", "Charlie", "Wednesday")
    
    assert m.action_items[0].task == "New first task"
    assert m.action_items[0].owner == "Charlie"
    assert m.action_items[0].deadline == "Wednesday"
    assert m.action_items[1].task == "Second task"
    assert m.action_items[1].owner == "Bob"
    assert m.action_items[1].deadline == "Tuesday"
