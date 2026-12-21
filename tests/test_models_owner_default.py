import pytest
from meeting_notes.models import ActionItem


def test_action_item_with_none_owner():
    item = ActionItem(task="a", owner=None)
    assert item.owner == "Unassigned"


def test_action_item_with_blank_string_owner():
    item = ActionItem(task="a", owner="  ")
    assert item.owner == "Unassigned"


def test_action_item_with_whitespace_only_owner():
    item = ActionItem(task="a", owner="\t\n")
    assert item.owner == "Unassigned"


def test_action_item_with_valid_owner():
    item = ActionItem(task="a", owner=" Priya ")
    assert item.owner == "Priya"
