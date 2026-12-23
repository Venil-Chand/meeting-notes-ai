import pytest
from meeting_notes.models import ActionItem
from meeting_notes.reconcile import dedupe_action_items


def test_dedupe_fills_deadline_from_duplicate():
    """When a duplicate has a deadline, fill the kept item's 'Not specified' deadline."""
    items = [
        ActionItem(task="Check the pricing page", owner="Priya"),
        ActionItem(task="Check the pricing page.", owner="priya", deadline="Friday")
    ]
    
    result = dedupe_action_items(items)
    
    assert len(result) == 1
    kept_item = result[0]
    assert kept_item.task == "Check the pricing page"
    assert kept_item.owner == "Priya"
    assert kept_item.deadline == "Friday"
    assert kept_item.quote == ""


def test_dedupe_fills_quote_from_duplicate():
    """When a duplicate has a quote, fill the kept item's empty quote."""
    items = [
        ActionItem(task="Check the pricing page", owner="Priya"),
        ActionItem(task="Check the pricing page.", owner="priya", quote="I'll check the pricing page by Friday.")
    ]
    
    result = dedupe_action_items(items)
    
    assert len(result) == 1
    kept_item = result[0]
    assert kept_item.task == "Check the pricing page"
    assert kept_item.owner == "Priya"
    assert kept_item.deadline == "Not specified"
    assert kept_item.quote == "I'll check the pricing page by Friday."


def test_dedupe_fills_both_deadline_and_quote_from_duplicate():
    """When a duplicate has both deadline and quote, fill both in the kept item."""
    items = [
        ActionItem(task="Check the pricing page", owner="Priya"),
        ActionItem(task="Check the pricing page.", owner="priya", 
                   deadline="Friday", quote="I'll check the pricing page by Friday.")
    ]
    
    result = dedupe_action_items(items)
    
    assert len(result) == 1
    kept_item = result[0]
    assert kept_item.task == "Check the pricing page"
    assert kept_item.owner == "Priya"
    assert kept_item.deadline == "Friday"
    assert kept_item.quote == "I'll check the pricing page by Friday."


def test_dedupe_does_not_fill_if_kept_has_deadline():
    """If kept item already has a deadline, don't overwrite it."""
    items = [
        ActionItem(task="Check the pricing page", owner="Priya", deadline="Monday"),
        ActionItem(task="Check the pricing page.", owner="priya", deadline="Friday")
    ]
    
    result = dedupe_action_items(items)
    
    assert len(result) == 1
    kept_item = result[0]
    assert kept_item.deadline == "Monday"


def test_dedupe_does_not_fill_if_kept_has_quote():
    """If kept item already has a quote, don't overwrite it."""
    items = [
        ActionItem(task="Check the pricing page", owner="Priya", quote="I'll check Monday."),
        ActionItem(task="Check the pricing page.", owner="priya", 
                   quote="I'll check Friday.")
    ]
    
    result = dedupe_action_items(items)
    
    assert len(result) == 1
    kept_item = result[0]
    assert kept_item.quote == "I'll check Monday."


def test_dedupe_acceptance_check():
    """Exact acceptance check from the task specification."""
    out = dedupe_action_items([ActionItem(task="Check the pricing page", owner="Priya"),
        ActionItem(task="Check the pricing page.", owner="priya", deadline="Friday", quote="I'll check the pricing page by Friday.")])
    assert [(a.task, a.owner, a.deadline, a.quote) for a in out] == [("Check the pricing page", "Priya", "Friday", "I'll check the pricing page by Friday.")]
