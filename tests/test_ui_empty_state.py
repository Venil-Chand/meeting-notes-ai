from streamlit.testing.v1 import AppTest


def page():
    from meeting_notes.models import MeetingNotes
    from meeting_notes.ui_results import render_results
    render_results(MeetingNotes(summary="Small talk only."))


def full(notes):
    from meeting_notes.models import MeetingNotes
    from meeting_notes.ui_results import render_results
    render_results(MeetingNotes(**notes))


def test_empty_state_shows_info():
    at = AppTest.from_function(page).run(timeout=60)
    assert any(i.value == "No decisions, action items or open questions were found in this transcript." for i in at.info)


def test_non_empty_decisions_no_info():
    at = AppTest.from_function(full, args=({"decisions": [{"text": "a"}]},)).run(timeout=60)
    assert not any("were found" in i.value for i in at.info)


def test_non_empty_action_items_no_info():
    at = AppTest.from_function(full, args=({"action_items": [{"task": "a"}]},)).run(timeout=60)
    assert not any("were found" in i.value for i in at.info)


def test_non_empty_open_questions_no_info():
    at = AppTest.from_function(full, args=({"open_questions": [{"text": "a"}]},)).run(timeout=60)
    assert not any("were found" in i.value for i in at.info)
