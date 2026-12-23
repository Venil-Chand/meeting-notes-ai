from meeting_notes.models import ActionItem


def test_action_item_owner_none_becomes_unassigned():
    assert ActionItem(task="a", owner=None).owner == "Unassigned"


def test_action_item_owner_blank_string_becomes_unassigned():
    assert ActionItem(task="a", owner="  ").owner == "Unassigned"


def test_action_item_owner_whitespace_stripped():
    assert ActionItem(task="a", owner=" Priya ").owner == "Priya"
