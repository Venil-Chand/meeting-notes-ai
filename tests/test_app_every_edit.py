import os
from streamlit.testing.v1 import AppTest

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"

def test_added_item_is_edited():
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Priya: I'll check the pricing page by Friday."
    at.run(timeout=60)
    press = lambda label: [b for b in at.button if b.label == label][0].click().run(timeout=60)
    tick = lambda: [c for c in at.checkbox if c.label == "Replace my edits"]
    
    press("Generate notes")
    assert "generated_notes" in at.session_state and at.session_state["generated_notes"] == at.session_state["notes"], "keep a copy of the generated notes"
    assert not tick(), "nothing has been edited yet"
    
    press("Add action item")
    assert at.session_state["edited"] is True and tick(), "an added item is an edit"
    
    kept = at.session_state["notes"]
    press("Generate notes")
    assert at.session_state["notes"] == kept, "a new generation must not overwrite the added item without the tick"
    at.session_state["notes"] = at.session_state["generated_notes"].model_copy(deep=True)
    at.run(timeout=60)
    assert at.session_state["edited"] is False and not tick(), "the same notes as generated are not edited"
