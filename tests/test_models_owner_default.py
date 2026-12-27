from meeting_notes.models import ActionItem


def test_action_item_with_none_owner():
    ai = ActionItem(task="a", owner=None)
    assert ai.owner == "Unassigned"


def test_action_item_with_blank_string_owner():
    ai = ActionItem(task="a", owner="  ")
    assert ai.owner == "Unassigned"


def test_action_item_with_whitespace_name():
    ai = ActionItem(task="a", owner=" Priya ")
    assert ai.owner == "Priya"


def test_action_item_with_valid_owner():
    ai = ActionItem(task="a", owner="John")
    assert ai.owner == "John"
