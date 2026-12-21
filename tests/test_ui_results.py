from streamlit.testing.v1 import AppTest


def page():
    from meeting_notes.models import MeetingNotes
    from meeting_notes.ui_results import render_results
    render_results(MeetingNotes(summary="Pricing.", action_items=[{"task": "Check the pricing page", "owner": "Priya",
                   "deadline": "Friday", "quote": "I'll check the pricing page by Friday."}]))


def test_render_results_with_quotes():
    at = AppTest.from_function(page).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert [h.value for h in at.subheader] == ["Summary", "Decisions", "Action items", "Open questions"]
    assert any("I'll check the pricing page by Friday." in c.value for c in at.caption), [c.value for c in at.caption]
    assert "Priya" in " ".join(m.value for m in at.markdown)
