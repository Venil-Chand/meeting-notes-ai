import csv
import io
import pytest
from meeting_notes.export_csv import action_items_to_csv
from meeting_notes.models import ActionItem


def test_action_items_to_csv_with_items():
    rows = list(csv.reader(io.StringIO(action_items_to_csv([
        ActionItem(task="Check pricing, page", owner="Priya", deadline="Friday", quote='She said "yes"'),
        ActionItem(task="Book a room")
    ]))))
    assert rows == [
        ["Task", "Owner", "Deadline", "Quote"],
        ["Check pricing, page", "Priya", "Friday", 'She said "yes"'],
        ["Book a room", "Unassigned", "Not specified", ""]
    ]


def test_action_items_to_csv_empty():
    result = action_items_to_csv([])
    rows = list(csv.reader(io.StringIO(result)))
    assert rows == [["Task", "Owner", "Deadline", "Quote"]]


def test_action_items_to_csv_single_item():
    item = ActionItem(task="Single task", owner="Alice", deadline="2024-01-01")
    result = action_items_to_csv([item])
    rows = list(csv.reader(io.StringIO(result)))
    assert len(rows) == 2
    assert rows[0] == ["Task", "Owner", "Deadline", "Quote"]
    assert rows[1][0] == "Single task"
