import os, datetime
from streamlit.testing.v1 import AppTest
from meeting_notes.export_md import markdown_download, notes_to_markdown
from meeting_notes.models import MeetingNotes


def test_notes_to_markdown_with_day():
    assert notes_to_markdown(MeetingNotes(), "Pricing sync", datetime.date(2027, 2, 4)).startswith("# Pricing sync\n\n_Date: 4 February 2027_\n\n## Summary")


def test_markdown_download_with_day():
    text, name = markdown_download(MeetingNotes(), "Pricing sync", datetime.date(2027, 2, 4))
    assert "_Date: 4 February 2027_" in text and name == "pricing-sync-2027-02-04.md", (text, name)


def test_app_title_date_inputs():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hi"
    at.session_state["notes"] = MeetingNotes(summary="x")
    at.run(timeout=60)
    assert [t for t in at.text_input if t.label == "Meeting title"][0].value == "Meeting notes"
    assert len([d for d in at.date_input if d.label == "Meeting date"]) == 1
    title = lambda: [t for t in at.text_input if t.label == "Meeting title"][0]
    link = lambda: [b.proto.url for b in at.get("download_button") if b.proto.label == "Download notes (Markdown)"]  # changes with the content
    seen = [link()]
    for text in ("Pricing sync", "Launch plan", "Budget"):
        title().input(text).run()
        assert not (errors := [e.message for e in at.exception]), errors
        assert title().value == text and link() not in seen, f"the title '{text}' does not reach the download: use the text the field returns, and always the same start value"
        seen.append(link())
    for day in (datetime.date(2027, 1, 5), datetime.date(2027, 1, 6), datetime.date(2027, 1, 7)):
        [d for d in at.date_input if d.label == "Meeting date"][0].set_value(day).run()
        assert not (errors := [e.message for e in at.exception]), errors
        assert link() not in seen, f"the date {day} does not reach the download"
        seen.append(link())
