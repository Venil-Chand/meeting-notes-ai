from streamlit.testing.v1 import AppTest


def page():
    from meeting_notes.models import MeetingNotes
    from meeting_notes.ui_results import render_results
    render_results(MeetingNotes(summary="Pricing.", decisions=[{"text": "Keep the logo", "quote": "We keep the logo."}],
                   open_questions=[{"text": "Who tests it?", "quote": "Who can test it?"}], action_items=[{"task": "Check the pricing page", "owner": "Priya",
                   "deadline": "Friday", "quote": "I'll check the pricing page by Friday."}]))


def test_render_results_shows_sections():
    at = AppTest.from_function(page).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert [h.value for h in at.subheader] == ["Summary", "Decisions", "Action items", "Open questions"]


def test_render_results_shows_quotes_in_captions():
    at = AppTest.from_function(page).run(timeout=60)
    shown, quotes = " ".join(m.value for m in at.markdown), " ".join(c.value for c in at.caption)
    for words in ("Pricing.", "Keep the logo", "Check the pricing page", "Priya", "Friday", "Who tests it?"):
        assert words in shown, f"not on the page: {words}"
    for words in ("We keep the logo.", "I'll check the pricing page by Friday.", "Who can test it?"):
        assert words in quotes, f"this quote is not shown under its item: {words}"


def test_render_results_uses_single_loop():
    source = open("meeting_notes/ui_results.py", encoding="utf-8").read()
    assert source.count("for title, key in") == 1, "show the three lists with one loop: for title, key in (('Decisions', 'decisions'), ('Action items', 'action_items'), ('Open questions', 'open_questions')): ...; other tasks build on this loop"
