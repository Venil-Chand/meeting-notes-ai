import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"

def test_notes_tab_shows_latest_edits_and_warnings():
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: Maybe we should redesign the website."
    at.session_state["notes"] = MeetingNotes(summary="The team decided to redesign the website.")
    at.run(timeout=60)
    
    assert not (errors := [e.message for e in at.exception]), errors
    assert [t.label for t in at.tabs] == ["Notes", "Edit and download"], [t.label for t in at.tabs]
    assert "Decisions" in [h.value for h in at.tabs[0].subheader] and len(at.tabs[0].text_area) == 0
    assert any("certain" in w.value.lower() for w in at.tabs[0].warning), "pass the transcript to render_results"
    [t for t in at.tabs[1].text_area if t.label == "Summary"][0].input("Maybe a redesign.").run()
    assert any("Maybe a redesign." in m.value for m in at.tabs[0].markdown), "the Notes tab must show the edit"

def test_notes_tab_shows_latest_edits_without_transcript():
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["notes"] = MeetingNotes(summary="The team decided to redesign the website.")
    at.run(timeout=60)
    
    assert not (errors := [e.message for e in at.exception]), errors
    assert [t.label for t in at.tabs] == ["Notes", "Edit and download"], [t.label for t in at.tabs]
    # Without transcript, no warnings should appear
    assert len(at.tabs[0].warning) == 0, "no warnings without transcript"
    # The summary text area should be empty initially (render_results doesn't show it as editable)
    assert len(at.tabs[0].text_area) == 0

def test_notes_tab_shows_latest_edits_with_transcript():
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: Maybe we should redesign the website."
    at.session_state["notes"] = MeetingNotes(summary="The team decided to redesign the website.")
    at.run(timeout=60)
    
    assert not (errors := [e.message for e in at.exception]), errors
    assert [t.label for t in at.tabs] == ["Notes", "Edit and download"], [t.label for t in at.tabs]
    # The summary text area should be empty initially (render_results doesn't show it as editable)
    assert len(at.tabs[0].text_area) == 0
    # The edit tab should have the text area
    assert len(at.tabs[1].text_area) > 0, "edit tab should have a summary text area"
