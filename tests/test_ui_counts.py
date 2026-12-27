from streamlit.testing.v1 import AppTest
from meeting_notes.render import count_label


def test_count_label():
    assert count_label(1, "action item", "action items") == "1 action item"
    assert count_label(0, "decision", "decisions") == "0 decisions"


def page():
    from meeting_notes.models import MeetingNotes
    from meeting_notes.ui_results import render_results
    render_results(MeetingNotes(action_items=[{"task": "a"}, {"task": "b"}]))


def test_captions_count():
    captions = [c.value for c in AppTest.from_function(page).run(timeout=60).caption]
    assert "2 action items" in captions and "0 decisions" in captions and "0 open questions" in captions
