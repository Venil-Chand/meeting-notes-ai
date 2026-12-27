from meeting_notes.models import ActionItem


def test_accepts_none_quote():
    assert ActionItem(task="a", quote=None).quote == ""


def test_strips_quote_text():
    assert ActionItem(task="a", quote=" I'll do it. ").quote == "I'll do it."


def test_handles_null_owner_and_deadline_with_none_quote():
    n = ActionItem(task="Book a room", owner=None, deadline="  ", quote=None)
    assert (n.owner, n.deadline, n.quote) == ("Unassigned", "Not specified", "")
