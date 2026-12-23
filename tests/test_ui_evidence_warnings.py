from streamlit.testing.v1 import AppTest


def test_t0130_r2():
    def page():
        from meeting_notes.models import MeetingNotes
        from meeting_notes.ui_results import render_results
        render_results(MeetingNotes(summary="x", warnings=["No supporting quote for action item: Book a room"]))
    at = AppTest.from_function(page).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert any(w.value == "No supporting quote for action item: Book a room" for w in at.warning)


def test_multiple_evidence_warnings_shown():
    def page2():
        from meeting_notes.models import MeetingNotes
        from meeting_notes.ui_results import render_results
        render_results(MeetingNotes(
            summary="x", 
            warnings=["Warning 1", "Warning 2"]
        ))
    at = AppTest.from_function(page2).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert len(at.warning) == 2
    assert at.warning[0].value == "Warning 1"
    assert at.warning[1].value == "Warning 2"


def test_empty_warnings_no_warning_component():
    def page3():
        from meeting_notes.models import MeetingNotes
        from meeting_notes.ui_results import render_results
        render_results(MeetingNotes(summary="x", warnings=[]))
    at = AppTest.from_function(page3).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert len(at.warning) == 0
