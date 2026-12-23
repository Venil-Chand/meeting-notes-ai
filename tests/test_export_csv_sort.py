import csv
import io
from meeting_notes.export_csv import action_items_to_csv
from meeting_notes.models import ActionItem


def test_t0205_r1():
    import csv, io
    from meeting_notes.export_csv import action_items_to_csv
    from meeting_notes.models import ActionItem
    rows = list(csv.reader(io.StringIO(action_items_to_csv([ActionItem(task="1"), ActionItem(task="2", owner="sam"), ActionItem(task="3", owner="Alex")], sort_by_owner=True))))
    assert [r[0] for r in rows[1:]] == ["3", "2", "1"]


def test_action_items_to_csv_sort_by_owner_empty():
    """Empty list returns only header."""
    csv_text = action_items_to_csv([], sort_by_owner=True)
    rows = list(csv.reader(io.StringIO(csv_text)))
    assert len(rows) == 1
    assert rows[0] == ['Task', 'Owner', 'Deadline', 'Quote']


def test_action_items_to_csv_sort_by_owner_false():
    """sort_by_owner=False keeps original order."""
    items = [
        ActionItem(task="1"),
        ActionItem(task="2", owner="sam"),
        ActionItem(task="3", owner="Alex")
    ]
    csv_text = action_items_to_csv(items, sort_by_owner=False)
    rows = list(csv.reader(io.StringIO(csv_text)))
    tasks = [r[0] for r in rows[1:]]
    assert tasks == ["1", "2", "3"]
