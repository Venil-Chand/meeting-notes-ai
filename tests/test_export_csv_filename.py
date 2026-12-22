import datetime
from meeting_notes.export_csv import csv_filename


def test_csv_filename_with_title():
    d = datetime.date(2027, 2, 5)
    assert csv_filename("Meeting notes", d) == "meeting-notes-action-items-2027-02-05.csv"


def test_csv_filename_with_accents():
    d = datetime.date(2027, 2, 5)
    result = csv_filename("Réunion", d)
    assert result == "reunion-action-items-2027-02-05.csv"


def test_csv_filename_empty_title():
    d = datetime.date(2027, 2, 5)
    assert csv_filename("", d) == "meeting-notes-action-items-2027-02-05.csv"
