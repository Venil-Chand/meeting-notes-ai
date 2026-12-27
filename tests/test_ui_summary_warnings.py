def test_t0125_08():
    from streamlit.testing.v1 import AppTest
    def page():
        from meeting_notes.models import MeetingNotes
        from meeting_notes.ui_results import render_results
        render_results(MeetingNotes(summary="The team decided to redesign the website."),
                       transcript='Alex: "Maybe we should redesign the website."')
    at = AppTest.from_function(page).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert any("certain" in w.value.lower() for w in at.warning)
    def plain():
        from meeting_notes.models import MeetingNotes
        from meeting_notes.ui_results import render_results
        render_results(MeetingNotes(summary="Short."))
    at = AppTest.from_function(plain).run(timeout=60)
    assert not [e.message for e in at.exception] and not [w.value for w in at.warning]
    import os
    from meeting_notes.models import MeetingNotes
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    app = AppTest.from_file(os.path.abspath("app.py"))
    app.session_state["transcript"] = 'Alex: "Maybe we should redesign the website."'
    app.session_state["notes"] = MeetingNotes(summary="The team decided to redesign the website.")
    app.run(timeout=60)
    assert not (errors := [e.message for e in app.exception]), errors
    assert any("certain" in w.value.lower() for w in app.warning), "app.py must pass the transcript to render_results"
