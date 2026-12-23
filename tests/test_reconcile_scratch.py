from meeting_notes.reconcile import remove_withdrawn
from meeting_notes.models import ActionItem


def test_remove_scratch_that():
    """Test that 'scratch that' removes the item whose quote is the sentence before it."""
    t = "Sam: I'll send the deck. Scratch that.\nPriya: I'll book the room."
    items = [
        ActionItem(task="Send the deck", owner="Sam", quote="I'll send the deck."), 
        ActionItem(task="Book the room", owner="Priya", quote="I'll book the room.")
    ]
    result = remove_withdrawn(items, t)
    assert [a.task for a in result] == ["Book the room"]


def test_remove_scratch_that_case_insensitive():
    """Test that 'scratch that' matching is case-insensitive."""
    t = "Sam: I'll send the deck. SCRATCH THAT.\nPriya: I'll book the room."
    items = [
        ActionItem(task="Send the deck", owner="Sam", quote="I'll send the deck."), 
        ActionItem(task="Book the room", owner="Priya", quote="I'll book the room.")
    ]
    result = remove_withdrawn(items, t)
    assert [a.task for a in result] == ["Book the room"]


def test_remove_scratch_that_no_match():
    """Test that 'scratch that' without matching quote doesn't affect items."""
    t = "Sam: I'll send the deck. Scratch that.\nPriya: I'll book the room."
    items = [
        ActionItem(task="Book the room", owner="Priya", quote="I'll book the room.")
    ]
    result = remove_withdrawn(items, t)
    assert len(result) == 1
    assert result[0].task == "Book the room"
