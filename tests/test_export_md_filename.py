import datetime
from meeting_notes.export_md import markdown_filename


def test_markdown_filename_simple():
    d = datetime.date(2027, 2, 4)
    assert markdown_filename("Meeting notes", d) == "meeting-notes-2027-02-04.md"


def test_markdown_filename_with_accents():
    d = datetime.date(2027, 2, 4)
    assert markdown_filename("Réunion d'équipe", d) == "reunion-d-equipe-2027-02-04.md"


def test_markdown_filename_empty_slug():
    d = datetime.date(2027, 2, 4)
    assert markdown_filename("  ***  ", d) == "meeting-notes-2027-02-04.md"
