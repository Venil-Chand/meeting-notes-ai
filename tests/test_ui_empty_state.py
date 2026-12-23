from streamlit.testing.v1 import AppTest


def page():
    from meeting_notes.models import MeetingNotes
    from meeting_notes.ui_results import render_results
    render_results(MeetingNotes(summary="Small talk only."))


def test_empty_transcript_shows_info_message():
    at = AppTest.from_function(page).run(timeout=60)
    assert any(i.value == "No decisions, action items or open questions were found in this transcript." for i in at.info)


def full():
    from meeting_notes.models import MeetingNotes
    from meeting_notes.ui_results import render_results
    render_results(MeetingNotes(action_items=[{"task": "a"}]))


def test_non_empty_transcript_does_not_show_info_message():
    assert not any("were found" in i.value for i in AppTest.from_function(full).run(timeout=60).info)
