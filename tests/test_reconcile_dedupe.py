from meeting_notes.models import ActionItem
from meeting_notes.reconcile import dedupe_action_items


def test_dedupe_same_owner_case_insensitive():
    items = [
        ActionItem(task="Check the pricing page", owner="Priya"),
        ActionItem(task="Check the pricing page.", owner="priya"),
    ]
    result = dedupe_action_items(items)
    assert len(result) == 1
    assert result[0].owner == "Priya"
    assert result[0].task == "Check the pricing page"


def test_dedupe_same_owner_different_task():
    items = [
        ActionItem(task="Check the pricing page", owner="Alex"),
        ActionItem(task="Check the pricing page.", owner="Alex"),
        ActionItem(task="Send the slides", owner="Sam"),
    ]
    result = dedupe_action_items(items)
    assert len(result) == 2
    tasks = [a.task for a in result]
    assert "Check the pricing page" in tasks
    assert "Send the slides" in tasks


def test_dedupe_different_owners_same_task():
    items = [
        ActionItem(task="Check the pricing page", owner="Priya"),
        ActionItem(task="Check the pricing page", owner="Alex"),
        ActionItem(task="Send the slides", owner="Sam"),
    ]
    result = dedupe_action_items(items)
    assert len(result) == 3
    owners = [a.owner for a in result]
    assert "Priya" in owners
    assert "Alex" in owners
    assert "Sam" in owners


def test_dedupe_similar_tasks_different_recipients():
    items = [
        ActionItem(task="Send the slides to Ben", owner="Sam"),
        ActionItem(task="Send the slides to Kim", owner="Sam"),
        ActionItem(task="Send slides to Ben.", owner="Sam"),
    ]
    result = dedupe_action_items(items)
    assert len(result) == 2
    tasks = [a.task for a in result]
    assert "Send the slides to Ben" in tasks
    assert "Send the slides to Kim" in tasks


def test_dedupe_keeps_first():
    items = [
        ActionItem(task="Check the pricing page", owner="Priya"),
        ActionItem(task="check the pricing page.", owner="priya"),
        ActionItem(task="CHECK THE PRICING PAGE", owner="PRIYA"),
    ]
    result = dedupe_action_items(items)
    assert len(result) == 1
    assert result[0].owner == "Priya"
    assert result[0].task == "Check the pricing page"


def test_dedupe_merges_deadline_and_quote():
    items = [
        ActionItem(task="Check the pricing page", owner="Priya"),
        ActionItem(task="Check the pricing page.", owner="priya", deadline="Friday", quote="I'll check it."),
    ]
    result = dedupe_action_items(items)
    assert len(result) == 1
    item = result[0]
    assert item.deadline == "Friday"
    assert item.quote == "I'll check it."


def test_dedupe_does_not_merge_if_details_already_set():
    items = [
        ActionItem(task="Check the pricing page", owner="Priya", deadline="Monday", quote="Already done"),
        ActionItem(task="Check the pricing page.", owner="priya", deadline="Friday", quote="Another one"),
    ]
    result = dedupe_action_items(items)
    assert len(result) == 1
    item = result[0]
    assert item.deadline == "Monday"
    assert item.quote == "Already done"


def test_dedupe_ignores_articles_in_task():
    items = [
        ActionItem(task="Review the document", owner="Alice"),
        ActionItem(task="Review a document", owner="alice"),
        ActionItem(task="Review the DOCUMENT!", owner="ALICE"),
    ]
    result = dedupe_action_items(items)
    assert len(result) == 1
    assert result[0].task == "Review the document"
