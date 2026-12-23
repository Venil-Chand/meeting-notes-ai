from streamlit.testing.v1 import AppTest


def test_render_results_with_action_item_quote():
    def page():
        from meeting_notes.models import MeetingNotes
        from meeting_notes.ui_results import render_results
        render_results(MeetingNotes(summary="Pricing.", action_items=[{"task": "Check the pricing page", "owner": "Priya",
                   "deadline": "Friday", "quote": "I'll check the pricing page by Friday."}]))

    at = AppTest.from_function(page).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert [h.value for h in at.subheader] == ["Summary", "Decisions", "Action items", "Open questions"]
    assert any("I'll check the pricing page by Friday." in c.value for c in at.caption), [c.value for c in at.caption]
    assert "Priya" in " ".join(m.value for m in at.markdown)


def test_render_results_empty_quotes():
    def page():
        from meeting_notes.models import MeetingNotes
        from meeting_notes.ui_results import render_results
        render_results(MeetingNotes(summary="Empty.", action_items=[{"task": "Do something", "owner": "Alice"}]))

    at = AppTest.from_function(page).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert len(at.caption) == 0


def test_render_results_multiple_items():
    def page():
        from meeting_notes.models import MeetingNotes
        from meeting_notes.ui_results import render_results
        render_results(MeetingNotes(
            summary="Multi.",
            decisions=[{"text": "Decision one", "quote": "Quote one"}],
            action_items=[
                {"task": "Task A", "owner": "Bob", "deadline": "Soon", "quote": "Quote A"},
                {"task": "Task B", "owner": "Carol", "deadline": "Later", "quote": ""}
            ],
            open_questions=[{"text": "Question one", "quote": "Quote Q"}]
        ))

    at = AppTest.from_function(page).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert len(at.subheader) == 4
    assert any("Quote one" in c.value for c in at.caption)
    assert any("Quote A" in c.value for c in at.caption)
    assert any("Question one" in m.value for m in at.markdown)
