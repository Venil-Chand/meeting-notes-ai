from streamlit.testing.v1 import AppTest


def page():
    import streamlit as st
    from meeting_notes.models import MeetingNotes
    from meeting_notes.ui_edit import render_editor
    real, heights = st.text_area, {}
    def text_area(label, *args, **kwargs):
        heights[label] = kwargs.get("height")
        return real(label, *args, **kwargs)
    st.text_area = text_area
    try:
        st.session_state["notes"] = MeetingNotes(summary="One. Two.", decisions=[{"text": "Launch on Tuesday"}])
        render_editor(st.session_state["notes"]) if render_editor.__code__.co_argcount else render_editor()
    finally:
        st.text_area = real
    st.session_state["heights"] = heights


def test_text_areas_have_height_content():
    at = AppTest.from_function(page).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    heights = at.session_state["heights"]
    for label in ("Summary", "Decisions (one per line)", "Open questions (one per line)"):
        assert heights.get(label) == "content", (label, "needs height='content'", heights)
