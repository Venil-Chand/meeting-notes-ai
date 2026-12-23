import pytest
from meeting_notes.models import ActionItem
from meeting_notes.reconcile import apply_corrections


def test_apply_corrections_changes_task():
    """Test that corrections are applied when 'I meant A, not B' is found."""
    transcript = "Priya: I'll check the pricing page by Friday.\n" \
                 "Priya: Sorry, I meant the FAQ page, not the pricing page."
    items = [ActionItem(task="Check the pricing page", owner="Priya", 
                       deadline="Friday")]
    
    result = apply_corrections(items, transcript)
    assert len(result) == 1
    assert result[0].task == "Check the FAQ page"


def test_apply_corrections_no_change_when_no_match():
    """Test that items remain unchanged when no correction pattern is found."""
    transcript = "Priya: All good."
    items = [ActionItem(task="Check the pricing page", owner="Priya", 
                       deadline="Friday")]
    
    result = apply_corrections(items, transcript)
    assert len(result) == 1
    assert result[0].task == "Check the pricing page"


def test_apply_corrections_preserves_other_fields():
    """Test that owner, deadline, and quote are preserved after correction."""
    transcript = "Priya: I meant the FAQ page, not the pricing page."
    items = [ActionItem(task="Check the pricing page", owner="Priya", 
                       deadline="Friday", quote="Original quote")]
    
    result = apply_corrections(items, transcript)
    assert result[0].owner == "Priya"
    assert result[0].deadline == "Friday"
    assert result[0].quote == "Original quote"


def test_apply_corrections_empty_items():
    """Test that empty items list returns empty list."""
    transcript = "Priya: I meant the FAQ page, not the pricing page."
    items: list[ActionItem] = []
    
    result = apply_corrections(items, transcript)
    assert len(result) == 0


def test_apply_corrections_multiple_items_only_matching_changed():
    """Test that only matching tasks are corrected."""
    transcript = "Priya: I meant the FAQ page, not the pricing page."
    items = [
        ActionItem(task="Check the pricing page", owner="Priya", deadline="Friday"),
        ActionItem(task="Review the documentation", owner="Priya", deadline="Monday")
    ]
    
    result = apply_corrections(items, transcript)
    assert len(result) == 2
    assert result[0].task == "Check the FAQ page"
    assert result[1].task == "Review the documentation"


def test_apply_corrections_case_insensitive():
    """Test that matching is case-insensitive."""
    transcript = "Priya: I meant the FAQ Page, not the Pricing Page."
    items = [ActionItem(task="Check the pricing page", owner="Priya", 
                       deadline="Friday")]
    
    result = apply_corrections(items, transcript)
    assert result[0].task == "Check the FAQ Page"


def test_apply_corrections_multiple_occurrences():
    """Test that all occurrences of B are replaced with A."""
    transcript = "Priya: I meant the FAQ page, not the pricing page."
    items = [ActionItem(task="Check the pricing page and update docs", owner="Priya", 
                       deadline="Friday")]
    
    result = apply_corrections(items, transcript)
    assert result[0].task == "Check the FAQ page and update docs"


def test_apply_corrections_no_the():
    """Test that 'the' is optional in the pattern."""
    transcript = "Priya: I meant FAQ page, not pricing page."
    items = [ActionItem(task="Check the pricing page", owner="Priya", 
                       deadline="Friday")]
    
    result = apply_corrections(items, transcript)
    assert result[0].task == "Check the FAQ page"
