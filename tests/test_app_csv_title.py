import os
import datetime
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes


def test_csv_and_markdown_filenames_use_inputs():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hi"
    at.session_state["notes"] = MeetingNotes(action_items=[{"task": "a"}])
    at.run(timeout=60)
    [t for t in at.text_input if t.label == "Meeting title"][0].input("Pricing sync").run()
    [d for d in at.date_input if d.label == "Meeting date"][0].set_value(datetime.date(2027, 2, 5)).run()
    assert at.session_state["export_names"]["csv"] == "pricing-sync-action-items-2027-02-05.csv"
    assert at.session_state["export_names"]["markdown"] == "pricing-sync-2027-02-05.md"
