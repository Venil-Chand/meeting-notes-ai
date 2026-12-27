import os
from streamlit.testing.v1 import AppTest

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"

def test_generate_notes_button_has_alt_g_shortcut():
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Priya: I'll check the pricing page by Friday."
    at.run(timeout=60)
    generate = [b for b in at.button if b.label == "Generate notes"]
    assert len(generate) == 1 and generate[0].proto.shortcut.lower() == "alt+g", [b.proto.shortcut for b in generate]
    generate[0].click().run(timeout=60)
    assert not at.error, f"the app shows an error after 'Generate notes': {[e.value for e in at.error]}"
    assert at.session_state["notes"].action_items
