from streamlit.testing.v1 import AppTest


def page():
    from meeting_notes.models import MeetingNotes
    from meeting_notes.ui_results import render_results
    render_results(MeetingNotes(summary="The team decided to redesign the website."),
                   transcript='Alex: "Maybe we should redesign the website."')


def plain():
    from meeting_notes.models import MeetingNotes
    from meeting_notes.ui_results import render_results
    render_results(MeetingNotes(summary="Short."))


def test_summary_warnings_shown_with_transcript():
    at = AppTest.from_function(page).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert any("certain" in w.value.lower() for w in at.warning)


def test_no_warnings_without_transcript():
    at = AppTest.from_function(plain).run(timeout=60)
    assert not [e.message for e in at.exception] and not [w.value for w in at.warning]
