import os
import datetime
from streamlit.testing.v1 import AppTest
from meeting_notes.export_md import markdown_download
from meeting_notes.models import MeetingNotes


def test_markdown_download_returns_correct_values():
    text, name = markdown_download(MeetingNotes(summary="Edited."), "Meeting notes", datetime.date(2027, 2, 4))
    assert "Edited." in text and name == "meeting-notes-2027-02-04.md"


def test_app_download_md_link_changes_with_content():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"

    def page(summary):
        at = AppTest.from_file(os.path.abspath("app.py"))
        at.session_state["transcript"] = "Alex: hi"
        at.session_state["notes"] = MeetingNotes(summary=summary)
        at.run(timeout=60)
        assert not (errors := [e.message for e in at.exception]), errors
        return at

    def link(at):
        return [b.proto.url for b in at.get("download_button") if b.proto.label == "Download notes (Markdown)"]

    at = page("First.")
    assert link(at) and link(at)[0].endswith(".md"), link(at)
    
    at_edited = page("Edited.")
    t_first = link(page("First."))
    t_edited = link(at_edited)
    assert t_edited != t_first, "the file must hold the notes with the latest edit"


def test_app_download_md_popover_and_key():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"

    def page(summary):
        at = AppTest.from_file(os.path.abspath("app.py"))
        at.session_state["transcript"] = "Alex: hi"
        at.session_state["notes"] = MeetingNotes(summary=summary)
        at.run(timeout=60)
        assert not (errors := [e.message for e in at.exception]), errors
        return at

    at = page("Edited.")
    labels = [b.proto.label for p in at.get("popover") for b in p.get("download_button")]
    assert "Download notes (Markdown)" in labels, "the download button belongs into the menu: downloads.download_button(...)"
    assert "downloads" in at.session_state, "st.popover needs key='downloads' and on_change='rerun'; otherwise the menu closes while the page saves the last field"
