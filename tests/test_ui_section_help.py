from streamlit.testing.v1 import AppTest
from meeting_notes.render import SECTION_HELP


def page():
    from meeting_notes.models import MeetingNotes
    from meeting_notes.ui_results import render_results
    render_results(MeetingNotes(summary="x"))


def test_section_help_tooltips():
    at = AppTest.from_function(page).run(timeout=60)
    helps = {h.value: h.proto.help for h in at.subheader}
    assert helps["Decisions"] == SECTION_HELP["Decisions"]
    assert helps["Open questions"] == SECTION_HELP["Open questions"]
