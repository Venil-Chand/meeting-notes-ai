import os
from streamlit.testing.v1 import AppTest

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"

def test_generate_notes_is_primary():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    button = lambda label: [b for b in at.button if b.label == label]
    assert button("Generate notes")[0].proto.type == "primary"

def test_clear_not_visible_without_transcript():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    button = lambda label: [b for b in at.button if b.label == label]
    assert not button("Clear transcript and results"), "nothing to clear yet"

def test_flow_with_sample_and_generation():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    button = lambda label: [b for b in at.button if b.label == label]
    
    button("Use this sample")[0].click().run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert len(button("Clear transcript and results")) == 1
    
    button("Generate notes")[0].click().run(timeout=60)
    assert not at.error, f"the app shows an error after 'Generate notes': {[e.value for e in at.error]}"
    assert at.session_state["notes"].action_items
    
    button("Clear transcript and results")[0].click().run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert not button("Clear transcript and results")
    assert not ("notes" in at.session_state and at.session_state["notes"])
