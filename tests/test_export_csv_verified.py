import csv, io
from meeting_notes.export_csv import action_items_to_csv
from meeting_notes.models import ActionItem


def test_action_items_to_csv_with_transcript():
    t = "Priya: I'll check the pricing page by Friday."
    rows = list(csv.reader(io.StringIO(action_items_to_csv([ActionItem(task="a", quote="I'll check the pricing page"), ActionItem(task="b", quote="never said")], transcript=t))))
    assert rows[0][-1] == "Quote found" and [r[-1] for r in rows[1:]] == ["yes", "no"]


def test_action_items_to_csv_without_transcript():
    items = [ActionItem(task="a", quote="some text")]
    result = action_items_to_csv(items, transcript=None)
    assert 'Quote found' not in result


def test_action_items_to_csv_empty_list_with_transcript():
    t = "Some transcript text."
    result = action_items_to_csv([], transcript=t)
    rows = list(csv.reader(io.StringIO(result)))
    assert len(rows) == 1
    assert rows[0][-1] == "Quote found"
