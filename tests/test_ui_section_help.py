from meeting_notes.render import SECTION_HELP
def test_t0211_08():
    from streamlit.testing.v1 import AppTest

    def page():
        from meeting_notes.models import MeetingNotes
        from meeting_notes.ui_results import render_results
        render_results(MeetingNotes(summary="x"))

    at = AppTest.from_function(page).run(timeout=60)
    helps = {h.value: h.proto.help for h in at.subheader}
    for title in ("Decisions", "Action items", "Open questions"):
        assert helps[title] == SECTION_HELP[title], f"the heading {title} needs its explanation"
