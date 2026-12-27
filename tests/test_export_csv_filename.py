import datetime
from meeting_notes.export_csv import csv_filename


def test_csv_filename_empty_title():
    d = datetime.date(2027, 2, 5)
    assert csv_filename("", d) == "meeting-notes-action-items-2027-02-05.csv"


def test_csv_filename_simple_title():
    d = datetime.date(2027, 2, 5)
    assert csv_filename("Meeting notes", d) == "meeting-notes-action-items-2027-02-05.csv"


def test_csv_filename_unicode_title():
    d = datetime.date(2027, 2, 5)
    assert csv_filename("Réunion", d) == "reunion-action-items-2027-02-05.csv"


def test_csv_filename_complex_title():
    d = datetime.date(2027, 2, 5)
    result = csv_filename("Q1: plan / review?", d)
    assert result == "q1-plan-review-action-items-2027-02-05.csv"
