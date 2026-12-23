import os
import datetime
from meeting_notes.export_md import notes_to_markdown
from meeting_notes.models import MeetingNotes


def test_notes_to_markdown_with_day():
    result = notes_to_markdown(MeetingNotes(), "Pricing sync", datetime.date(2027, 2, 4))
    assert result.startswith("# Pricing sync\n\n_Date: 4 February 2027_\n\n## Summary")


def test_notes_to_markdown_without_day():
    result = notes_to_markdown(MeetingNotes(), "Pricing sync")
    assert "# Pricing sync" in result
    assert "_Date:" not in result


def test_app_meeting_title_date_inputs():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hi"
    at.session_state["notes"] = MeetingNotes(summary="x")
    at.run(timeout=60)
    assert [t for t in at.text_input if t.label == "Meeting title"][0].value == "Meeting notes"
    assert len([d for d in at.date_input if d.label == "Meeting date"]) == 1
