from meeting_notes.models import ActionItem


def test_action_item_accepts_none_quote():
    item = ActionItem(task="a", quote=None)
    assert item.quote == ""


def test_action_item_strips_quote():
    item = ActionItem(task="a", quote=" I'll do it. ")
    assert item.quote == "I'll do it."


def test_action_item_with_none_owner_deadline_and_quote():
    n = ActionItem(task="Book a room", owner=None, deadline="  ", quote=None)
    assert (n.owner, n.deadline, n.quote) == ("Unassigned", "Not specified", "")


def test_action_item_with_empty_string_quote():
    item = ActionItem(task="a", quote="")
    assert item.quote == ""
