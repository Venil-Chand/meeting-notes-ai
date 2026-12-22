from streamlit.testing.v1 import AppTest


def page():
    from meeting_notes.models import MeetingNotes
    from meeting_notes.ui_results import render_results
    render_results(MeetingNotes(summary="Small talk only."))


def full():
    from meeting_notes.models import MeetingNotes
    from meeting_notes.ui_results import render_results
    render_results(MeetingNotes(action_items=[{"task": "a"}]))


def test_empty_state_shows_info_message():
    """Test that an empty transcript shows the info message."""
    at = AppTest.from_function(page).run(timeout=60)
    assert any(i.value == "No decisions, action items or open questions were found in this transcript." for i in at.info)


def test_non_empty_state_does_not_show_info_message():
    """Test that a non-empty transcript does not show the info message."""
    at = AppTest.from_function(full).run(timeout=60)
    assert not any("were found" in i.value for i in at.info)
