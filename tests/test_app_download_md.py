import os
import datetime
from streamlit.testing.v1 import AppTest
from meeting_notes.export_md import markdown_download
from meeting_notes.models import MeetingNotes


def test_markdown_download_returns_correct_text_and_filename():
    text, name = markdown_download(MeetingNotes(summary="Edited."), "Meeting notes", datetime.date(2027, 2, 4))
    assert "Edited." in text and name == "meeting-notes-2027-02-04.md"


def test_app_download_button_exists():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hi"
    at.session_state["notes"] = MeetingNotes(summary="Edited.")
    at.run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert any(b.proto.label == "Download notes (Markdown)" for b in at.get("download_button"))
