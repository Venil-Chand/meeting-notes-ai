import csv, io
from meeting_notes.export_csv import action_items_to_csv
from meeting_notes.models import ActionItem


def test_action_items_to_csv_sort_by_owner():
    rows = list(csv.reader(io.StringIO(action_items_to_csv([ActionItem(task="1"), ActionItem(task="2", owner="sam"), ActionItem(task="3", owner="Alex")], sort_by_owner=True))))
    assert [r[0] for r in rows[1:]] == ["3", "2", "1"]


def test_action_items_to_csv_sort_by_owner_unassigned_last():
    rows = list(csv.reader(io.StringIO(action_items_to_csv([ActionItem(task="1", owner="Unassigned"), ActionItem(task="2", owner="sam")], sort_by_owner=True))))
    assert [r[0] for r in rows[1:]] == ["2", "1"]


def test_action_items_to_csv_sort_by_owner_false():
    rows = list(csv.reader(io.StringIO(action_items_to_csv([ActionItem(task="1"), ActionItem(task="2", owner="sam")], sort_by_owner=False))))
    assert [r[0] for r in rows[1:]] == ["1", "2"]
