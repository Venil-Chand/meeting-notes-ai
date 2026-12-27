from meeting_notes.models import ActionItem
from meeting_notes.reconcile import dedupe_action_items


def test_t0201_02():
    """Test merging deadline and quote from a duplicate."""
    out = dedupe_action_items([ActionItem(task="Check the pricing page", owner="Priya"),
        ActionItem(task="Check the pricing page.", owner="priya", deadline="Friday", quote="I'll check the pricing page by Friday.")])
    assert [(a.task, a.owner, a.deadline, a.quote) for a in out] == [("Check the pricing page", "Priya", "Friday", "I'll check the pricing page by Friday.")]


def test_merge_deadline_and_quote_from_duplicate():
    """Test that deadline and quote are merged from a duplicate item."""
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


def test_no_merge_when_deadline_already_set():
    """Test that deadline is not overwritten if already set."""
    items = [
        ActionItem(task="Check the pricing page", owner="Priya", deadline="Monday"),
        ActionItem(task="Check the pricing page.", owner="priya", 
                   deadline="Friday", quote="I'll check it.")
    ]
    
    result = dedupe_action_items(items)
    
    assert len(result) == 1
    kept_item = result[0]
    assert kept_item.deadline == "Monday"


def test_no_merge_when_quote_already_set():
    """Test that quote is not overwritten if already set."""
    items = [
        ActionItem(task="Check the pricing page", owner="Priya", quote="I'll do it."),
        ActionItem(task="Check the pricing page.", owner="priya", 
                   deadline="Friday", quote="I'll check it.")
    ]
    
    result = dedupe_action_items(items)
    
    assert len(result) == 1
    kept_item = result[0]
    assert kept_item.quote == "I'll do it."
