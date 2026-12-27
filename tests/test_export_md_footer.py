from meeting_notes.export_md import notes_to_markdown
from meeting_notes.models import MeetingNotes


def test_footer_with_model():
    notes = MeetingNotes()
    result = notes_to_markdown(notes, model="gemma4:e4b")
    assert result.endswith("\n_Generated locally with gemma4:e4b. Review before sharing._\n")


def test_no_footer_without_model():
    notes = MeetingNotes()
    result = notes_to_markdown(notes)
    assert "Generated locally" not in result


def test_footer_with_empty_string_model():
    notes = MeetingNotes()
    result = notes_to_markdown(notes, model="")
    assert "Generated locally" not in result
