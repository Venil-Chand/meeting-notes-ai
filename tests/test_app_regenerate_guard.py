import os
from streamlit.testing.v1 import AppTest

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"

def test_generate_notes_and_edit_then_replace():
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Priya: I'll check the pricing page by Friday."
    at.run(timeout=60)
    
    def generate():
        [b for b in at.button if b.label == "Generate notes"][0].click().run(timeout=60)
        assert not (errors := [e.message for e in at.exception]), errors
        assert not at.error, f"the app shows an error after 'Generate notes': {[e.value for e in at.error]}"
    
    tick = lambda: [c for c in at.checkbox if c.label == "Replace my edits"]
    
    generate()
    at.run(timeout=60)
    assert not at.session_state["edited"] and not tick(), "freshly generated notes are not edited"
    
    [t for t in at.text_area if t.label == "Summary"][0].input("My careful edit.").run(timeout=60)
    assert at.session_state["edited"] and tick(), "changed notes are edited: compare them with st.session_state['generated_notes'] above the button"
    
    generate()
    assert at.session_state["notes"].summary == "My careful edit.", "without the tick the edits must stay"
    assert any("Replace my edits" in w.value for w in at.warning), [w.value for w in at.warning]
    
    tick()[0].check().run(timeout=60)
    generate()
    assert at.session_state["notes"].summary != "My careful edit.", "with the tick new notes are generated"
    at.run(timeout=60)
    assert not tick(), "the new notes are not edited"
