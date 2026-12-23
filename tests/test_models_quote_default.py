from meeting_notes.models import ActionItem


def test_quote_none_becomes_empty():
    assert ActionItem(task="a", quote=None).quote == ""


def test_quote_whitespace_stripped():
    assert ActionItem(task="a", quote=" I'll do it. ").quote == "I'll do it."


def test_other_fields_with_null_quote():
    n = ActionItem(task="Book a room", owner=None, deadline="  ", quote=None)
    assert (n.owner, n.deadline, n.quote) == ("Unassigned", "Not specified", "")
