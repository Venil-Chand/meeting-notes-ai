from streamlit.testing.v1 import AppTest


def page():
    from meeting_notes.models import MeetingNotes
    from meeting_notes.ui_results import render_results
    render_results(MeetingNotes(not_decided=[{"text": "Redesign the website", "quote": "Maybe we should redesign the website."}]))


def empty():
    from meeting_notes.models import MeetingNotes
    from meeting_notes.ui_results import render_results
    render_results(MeetingNotes())


def test_proposals_not_decided_shown():
    at = AppTest.from_function(page).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert [e.label for e in at.expander] == ["Proposals not decided"]
    assert "Redesign the website" in " ".join(m.value for m in at.expander[0].markdown)


def test_proposals_not_decided_hidden_when_empty():
    at = AppTest.from_function(empty).run(timeout=60)
    assert len(at.expander) == 0
