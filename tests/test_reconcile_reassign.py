import pytest

from meeting_notes.models import ActionItem
from meeting_notes.reconcile import apply_reassignments


def test_t0201_04():
    from meeting_notes.reconcile import apply_reassignments
    from meeting_notes.models import ActionItem
    t = "Priya: I'll check the pricing page by Friday.\nAlex: Actually, Sam will take the pricing check instead."
    items = [ActionItem(task="Check the pricing page", owner="Priya"), ActionItem(task="Book a room", owner="Priya")]
    assert [(a.task, a.owner) for a in apply_reassignments(items, t)] == [("Check the pricing page", "Sam"), ("Book a room", "Priya")]


def test_apply_reassignments_no_match():
    """Test when no reassignment pattern is found."""
    t = "Priya: I'll check the pricing page by Friday.\nAlex: Let's discuss this later."
    items = [ActionItem(task="Check the pricing page", owner="Priya")]
    result = apply_reassignments(items, t)
    
    assert [(a.task, a.owner) for a in result] == [("Check the pricing page", "Priya")]


def test_apply_reassignments_multiple_items():
    """Test reassignment with multiple items sharing keywords."""
    t = "Priya: I'll handle the report.\nAlex: Actually, Sam will take over the report instead."
    items = [ActionItem(task="Write the report", owner="Priya"), 
             ActionItem(task="Review the report", owner="Priya")]
    result = apply_reassignments(items, t)
    
    assert [(a.task, a.owner) for a in result] == [("Write the report", "Sam"), ("Review the report", "Sam")]


def test_apply_reassignments_empty_items():
    """Test with empty items list."""
    t = "Alex: Sam will take over the task instead."
    items = []
    result = apply_reassignments(items, t)
    
    assert result == []
