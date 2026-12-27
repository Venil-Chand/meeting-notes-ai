from streamlit.testing.v1 import AppTest


def page():
    from meeting_notes.models import MeetingNotes
    from meeting_notes.ui_results import render_results
    render_results(MeetingNotes(summary="x", warnings=["No supporting quote for action item: Book a room"]))


def test_warnings_rendered():
    at = AppTest.from_function(page).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert any(w.value == "No supporting quote for action item: Book a room" for w in at.warning)


def test_empty_warnings_no_warning():
    from meeting_notes.models import MeetingNotes
    from meeting_notes.ui_results import render_results

    def page2():
        from meeting_notes.models import MeetingNotes
        from meeting_notes.ui_results import render_results
        render_results(MeetingNotes(summary="x", warnings=[]))

    at = AppTest.from_function(page2).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert len(at.warning) == 0


def test_multiple_warnings():
    from meeting_notes.models import MeetingNotes
    from meeting_notes.ui_results import render_results

    def page3():
        from meeting_notes.models import MeetingNotes
        from meeting_notes.ui_results import render_results
        render_results(MeetingNotes(summary="x", warnings=["w1", "w2"]))

    at = AppTest.from_function(page3).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert len(at.warning) == 2
    values = [w.value for w in at.warning]
    assert "w1" in values and "w2" in values
