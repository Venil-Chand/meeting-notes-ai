import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"


def start(transcript):
    at = AppTest.from_file(os.path.abspath("app.py"))
    if transcript:
        at.session_state["transcript"] = transcript
    at.session_state["notes"] = MeetingNotes(
        summary="Prices.",
        action_items=[{"task": "Update the page", "owner": "Priya", "quote": "I'll update the page."}]
    )
    return at.run(timeout=60)


def test_notes_tab_has_two_columns():
    at = start("Priya: I'll update the page. Thanks.")
    tab = at.tabs[0]
    assert len(tab.columns) == 2, f"{len(tab.columns)} columns in the Notes tab; they must be made inside the block with notes_tab:"
    left, right = tab.columns
    assert "Action items" in [h.value for h in left.subheader] and not right.subheader
    talk = [h.value for h in right.get("html")]
    assert len(talk) == 1 and '<mark class="action">I&#x27;ll update the page.</mark> Thanks.' in talk[0], talk


def test_marks_follow_latest_notes_after_edit():
    at = start("Priya: I'll update the page. Thanks.")
    [b for b in at.button if b.label == "Delete action item 1"][0].click().run(timeout=60)
    assert "<mark" not in at.tabs[0].columns[1].get("html")[0].value, "after an edit the marks must follow the latest notes"


def test_right_column_empty_without_transcript():
    at = start("")
    assert not start("").tabs[0].columns[1].get("html"), "without a transcript the right column is empty"
