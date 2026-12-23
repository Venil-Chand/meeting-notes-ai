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


def test_footer_with_different_model():
    notes = MeetingNotes(summary="Test summary")
    result = notes_to_markdown(notes, model="qwen3.5:latest")
    expected_suffix = "\n_Generated locally with qwen3.5:latest. Review before sharing._\n"
    assert result.endswith(expected_suffix)
