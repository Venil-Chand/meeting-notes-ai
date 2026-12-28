from streamlit.testing.v1 import AppTest


def page():
    import streamlit as st
    from meeting_notes.models import MeetingNotes
    from meeting_notes.ui_results import render_results
    t = "Alex: We agreed to use the blue logo.\nKim: And we stick with Acme for hosting."
    render_results(MeetingNotes(summary="Two choices.", decisions=[{"text": "Use the blue logo", "quote": "We agreed to use the blue logo."}]), *([t] if st.session_state.get("with_transcript") else []))


def test_missed_decisions_shown():
    at = AppTest.from_function(page)
    at.session_state["with_transcript"] = True
    at.run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    said = [i.value for i in at.info]
    assert len(said) == 1, f"show the message once, for the decisions only: if key == 'decisions' and transcript: ...; now shown {len(said)} times"
    assert said == ["This sounds like a decision, but it is not in the list: \u201cAnd we stick with Acme for hosting.\u201d"], r"write the quotation marks as the escapes \u201c and \u201d: st.info(f'This sounds like a decision, but it is not in the list: \u201c{sentence}\u201d'); now shown: " + repr(said[0])


def test_no_transcript_quiet():
    quiet = AppTest.from_function(page).run(timeout=60)
    assert not quiet.exception and not quiet.info, [i.value for i in quiet.info]
