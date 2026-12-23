import pytest

from meeting_notes.models import ActionItem
from meeting_notes.reconcile import remove_withdrawn


def test_remove_withdrawn_never_mind():
    """Test that 'never mind the FAQ' removes the FAQ action item."""
    transcript = "Sam: I'll update the FAQ.\nAlex: Never mind the FAQ, it's fine."
    items = [
        ActionItem(task="Update the FAQ", owner="Sam"),
        ActionItem(task="Book the room", owner="Priya")
    ]
    
    result = remove_withdrawn(items, transcript)
    assert [a.task for a in result] == ["Book the room"]


def test_remove_withdrawn_no_need_to():
    """Test that 'no need to book the room after all' removes the item."""
    transcript = "Priya: I'll book the room.\nPriya: No need to book the room after all."
    items = [ActionItem(task="Book the room", owner="Priya")]
    
    result = remove_withdrawn(items, transcript)
    assert result == []


def test_remove_withdrawn_forget_about():
    """Test that 'forget about the report' removes the report action item."""
    transcript = "Sam: I'll write the report.\nAlex: Forget about the report."
    items = [
        ActionItem(task="Write the report", owner="Sam"),
        ActionItem(task="Send the email", owner="Priya")
    ]
    
    result = remove_withdrawn(items, transcript)
    assert [a.task for a in result] == ["Send the email"]


def test_remove_withdrawn_no_overlap():
    """Test that items without overlapping key words are kept."""
    transcript = "Sam: I'll update the FAQ.\nAlex: Never mind the FAQ."
    items = [
        ActionItem(task="Update the FAQ", owner="Sam"),
        ActionItem(task="Write a new report", owner="Priya")
    ]
    
    result = remove_withdrawn(items, transcript)
    assert len(result) == 1
    assert result[0].task == "Write a new report"


def test_remove_withdrawn_multiple_phrases():
    """Test handling multiple withdrawal phrases."""
    transcript = (
        "Sam: I'll update the FAQ.\nAlex: Never mind the FAQ.\n"
        "Priya: I'll book the room.\nSam: No need to book the room."
    )
    items = [
        ActionItem(task="Update the FAQ", owner="Sam"),
        ActionItem(task="Book the room", owner="Priya")
    ]
    
    result = remove_withdrawn(items, transcript)
    assert result == []


def test_remove_withdrawn_empty_items():
    """Test with empty items list."""
    transcript = "Alex: Never mind the FAQ."
    items = []
    
    result = remove_withdrawn(items, transcript)
    assert result == []


def test_remove_withdrawn_no_withdrawal_phrase():
    """Test when there's no withdrawal phrase in transcript."""
    transcript = "Sam: I'll update the FAQ.\nAlex: Great idea!"
    items = [
        ActionItem(task="Update the FAQ", owner="Sam"),
        ActionItem(task="Book the room", owner="Priya")
    ]
    
    result = remove_withdrawn(items, transcript)
    assert len(result) == 2
    assert [a.task for a in result] == ["Update the FAQ", "Book the room"]
