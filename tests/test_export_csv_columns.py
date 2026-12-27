from meeting_notes.export_csv import action_items_to_csv
from meeting_notes.models import ActionItem


def test_action_items_to_csv_without_quote():
    items = [ActionItem(task="t", quote="q")]
    result = action_items_to_csv(items, include_quote=False)
    expected = "Task,Owner,Deadline\r\nt,Unassigned,Not specified\r\n"
    assert result == expected


def test_action_items_to_csv_with_quote():
    items = [ActionItem(task="t", quote="q")]
    result = action_items_to_csv(items, include_quote=True)
    expected = "Task,Owner,Deadline,Quote\r\nt,Unassigned,Not specified,q\r\n"
    assert result == expected


def test_action_items_to_csv_empty_list_without_quote():
    items: list[ActionItem] = []
    result = action_items_to_csv(items, include_quote=False)
    expected = "Task,Owner,Deadline\r\n"
    assert result == expected
