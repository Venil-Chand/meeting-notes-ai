import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"

def test_tabs_order_and_content():
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: Maybe we should redesign the website."
    at.session_state["notes"] = MeetingNotes(summary="The team decided to redesign the website.")
    at.run(timeout=60)
    
    assert not (errors := [e.message for e in at.exception]), errors
    assert [t.label for t in at.tabs] == ["Notes", "Edit and download"], [t.label for t in at.tabs]
    assert "Decisions" in [h.value for h in at.tabs[0].subheader] and len(at.tabs[0].text_area) == 0
    assert any("certain" in w.value.lower() for w in at.tabs[0].warning), "pass the transcript to render_results"
    assert "view" in at.session_state and at.session_state["view"] == "Notes", "st.tabs needs key='view' and on_change='rerun'; otherwise the page jumps back to the first tab after an edit"
    
    at.session_state["view"] = "Edit and download"
    at.run(timeout=60)
    
    [t for t in at.tabs[1].text_area if t.label == "Summary"][0].input("Maybe a redesign.").run()
    assert any("Maybe a redesign." in m.value for m in at.tabs[0].markdown), "the Notes tab must show the edit"
    assert at.session_state["view"] == "Edit and download", "the open tab must stay open after an edit"
