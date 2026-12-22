import pytest
from meeting_notes.models import ActionItem
from meeting_notes.reconcile import dedupe_action_items


def test_dedupe_same_task_different_punctuation():
    items = [
        ActionItem(task="Check the pricing page", owner="Priya"),
        ActionItem(task="Check the pricing page.", owner="priya"),
        ActionItem(task="Check the pricing page", owner="Alex"),
        ActionItem(task="Send the slides", owner="Sam")
    ]
    result = dedupe_action_items(items)
    assert [(a.task, a.owner) for a in result] == [
        ("Check the pricing page", "Priya"),
        ("Check the pricing page", "Alex"),
        ("Send the slides", "Sam")
    ]


def test_dedupe_different_tasks_same_owner():
    items = [
        ActionItem(task="Review budget", owner="Alice"),
        ActionItem(task="Prepare report", owner="Alice"),
    ]
    result = dedupe_action_items(items)
    assert len(result) == 2


def test_dedupe_empty_list():
    items: list[ActionItem] = []
    assert dedupe_action_items(items) == []
