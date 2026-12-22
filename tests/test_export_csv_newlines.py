import csv, io
from meeting_notes.export_csv import action_items_to_csv
from meeting_notes.models import ActionItem


def test_action_items_to_csv_with_crlf_in_cell():
    text = action_items_to_csv([ActionItem(task="Line one\r\nline two", quote="a\rb")])
    assert text.startswith("Task,Owner,Deadline,Quote\r\n") and text.endswith("\r\n")
    rows = list(csv.reader(io.StringIO(text, newline="")))
    assert rows[1][0] == "Line one\nline two" and rows[1][3] == "a\nb"


def test_action_items_to_csv_with_cr_in_cell():
    text = action_items_to_csv([ActionItem(task="Line one\rline two", quote="a\rb")])
    assert text.startswith("Task,Owner,Deadline,Quote\r\n") and text.endswith("\r\n")
    rows = list(csv.reader(io.StringIO(text, newline="")))
    assert rows[1][0] == "Line one\nline two" and rows[1][3] == "a\nb"


def test_action_items_to_csv_empty_list():
    text = action_items_to_csv([])
    assert text == "Task,Owner,Deadline,Quote\r\n"
