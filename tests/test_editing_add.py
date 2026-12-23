import pytest

from meeting_notes.editing import add_action_item
from meeting_notes.models import MeetingNotes


def test_add_action_item_appends_new_item():
    """Test that add_action_item appends a new ActionItem with default values."""
    n = MeetingNotes(action_items=[{"task": "a"}])
    m = add_action_item(n)
    
    assert [a.task for a in m.action_items] == ["a", "New action item"]
    assert (m.action_items[1].owner, m.action_items[1].deadline) == ("Unassigned", "Not specified")
    assert len(n.action_items) == 1


def test_add_action_item_preserves_original():
    """Test that add_action_item does not modify the original notes."""
    n = MeetingNotes(action_items=[{"task": "original"}])
    m = add_action_item(n)
    
    assert len(n.action_items) == 1
    assert n.action_items[0].task == "original"


def test_add_action_item_with_empty_notes():
    """Test that add_action_item works with empty action items list."""
    n = MeetingNotes()
    m = add_action_item(n)
    
    assert len(m.action_items) == 1
    assert m.action_items[0].task == "New action item"
