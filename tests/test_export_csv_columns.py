import csv
import io
import pytest
from meeting_notes.export_csv import action_items_to_csv
from meeting_notes.models import ActionItem


def test_action_items_to_csv_without_quote():
    items = [ActionItem(task="t", quote="q")]
    result = action_items_to_csv(items, include_quote=False)
    rows = list(csv.reader(io.StringIO(result)))
    assert rows == [["Task", "Owner", "Deadline"], ["t", "Unassigned", "Not specified"]]


def test_action_items_to_csv_with_quote():
    items = [ActionItem(task="t", quote="q")]
    result = action_items_to_csv(items, include_quote=True)
    rows = list(csv.reader(io.StringIO(result)))
    assert rows == [["Task", "Owner", "Deadline", "Quote"], ["t", "Unassigned", "Not specified", "q"]]


def test_action_items_to_csv_empty_list_without_quote():
    items = []
    result = action_items_to_csv(items, include_quote=False)
    rows = list(csv.reader(io.StringIO(result)))
    assert rows == [["Task", "Owner", "Deadline"]]
