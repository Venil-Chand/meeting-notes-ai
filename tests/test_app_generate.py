import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes


def test_generate_notes_from_sample():
    """Generate notes from a sample transcript."""
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    [r for r in at.radio if r.label == "Transcript source"][0].set_value("Try a sample").run()
    [b for b in at.button if b.label == "Use this sample"][0].click().run()
    [b for b in at.button if b.label == "Generate notes"][0].click().run()
    assert not (errors := [e.message for e in at.exception]), errors
    assert isinstance(at.session_state["notes"], MeetingNotes)
    text = " ".join(m.value for m in at.markdown)
    assert "Priya" in text and "Friday" in text
