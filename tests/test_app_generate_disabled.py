import os
from streamlit.testing.v1 import AppTest

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"

def test_generate_button_disabled_without_transcript():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    
    # Check that the button is disabled and caption is shown when no transcript exists
    generate_buttons = [b for b in at.button if b.label == "Generate notes"]
    assert len(generate_buttons) > 0, "No 'Generate notes' button found"
    assert generate_buttons[0].disabled, "'Generate notes' button should be disabled without a transcript"
    
    captions = [c.value for c in at.caption]
    assert any(c == "Choose a transcript first." for c in captions), \
        f"Expected caption 'Choose a transcript first.' not found in {captions}"


def test_generate_button_enabled_with_transcript():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    
    # Set a transcript in session state
    at.session_state["transcript"] = "Alex: hi"
    at.run(timeout=60)
    
    # Check that the button is now enabled and caption is gone
    generate_buttons = [b for b in at.button if b.label == "Generate notes"]
    assert len(generate_buttons) > 0, "No 'Generate notes' button found"
    assert not generate_buttons[0].disabled, "'Generate notes' button should be enabled with a transcript"
    
    captions = [c.value for c in at.caption]
    assert not any(c == "Choose a transcript first." for c in captions), \
        f"Caption 'Choose a transcript first.' should not appear when transcript exists: {captions}"


def test_transcript_persistence():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    
    # Set a transcript
    at.session_state["transcript"] = "Alex: hi"
    at.run(timeout=60)
    
    # Verify the transcript is still there after rerun
    assert at.session_state.get("transcript") == "Alex: hi", \
        f"Transcript was lost: {at.session_state.get('transcript')}"
