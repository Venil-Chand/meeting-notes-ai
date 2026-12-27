import os
from streamlit.testing.v1 import AppTest

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"

def test_generated_notes_is_deep_copy_and_forgets_last_deleted():
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Priya: I'll check the pricing page by Friday."
    at.run(timeout=60)
    press = lambda label: [b for b in at.button if b.label == label][0].click().run(timeout=60)
    tick = lambda: [c for c in at.checkbox if c.label == "Replace my edits"]
    
    press("Generate notes")
    assert not at.error, f"the app shows an error after 'Generate notes': {[e.value for e in at.error]}"
    assert "generated_notes" in at.session_state and at.session_state["generated_notes"] == at.session_state["notes"], "keep a copy of the generated notes"
    assert not tick(), "nothing has been edited yet"
    
    at.session_state["notes"].action_items.clear()
    assert at.session_state["generated_notes"].action_items, "generated_notes must be a copy of its own: .model_copy(deep=True)"
    
    at.session_state["notes"] = at.session_state["generated_notes"].model_copy(deep=True)
    at.run(timeout=60)
    press("Add action item")
    assert at.session_state["edited"] is True and tick(), "an added item is an edit"
    
    kept = at.session_state["notes"]
    press("Generate notes")
    assert at.session_state["notes"] == kept, "a new generation must not overwrite the added item without the tick"
    
    at.session_state["notes"] = at.session_state["generated_notes"].model_copy(deep=True)
    at.run(timeout=60)
    assert at.session_state["edited"] is False and not tick(), "the same notes as generated are not edited"
    
    at.session_state["last_deleted"] = (0, at.session_state["notes"].action_items[0])
    press("Generate notes")
    assert "last_deleted" not in at.session_state or not at.session_state["last_deleted"], "new notes: there is no deletion to undo any more"
