import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"

def test_t0208_02():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    clear = lambda: [b for b in at.button if b.label == "Clear transcript and results"]
    assert not clear(), "nothing to clear yet"
    [b for b in at.button if b.label == "Use this sample"][0].click().run(timeout=60)
    assert len(clear()) == 1, "the button appears as soon as a transcript is chosen"
    at.session_state["transcript"] = "Priya: secret plans"
    at.session_state["notes"] = MeetingNotes(summary="secret")
    at.session_state["last_deleted"] = (0, "secret item")
    at.run(timeout=60)
    clear()[0].click().run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    for key in ("transcript", "notes", "generated_notes", "last_error", "last_deleted"):
        assert key not in at.session_state or not at.session_state[key], key
    assert not clear(), "nothing to clear any more"
    gone = lambda: "transcript" not in at.session_state or not at.session_state["transcript"]
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    [r for r in at.radio if r.label == "Transcript source"][0].set_value("Upload a file").run(timeout=60)
    at.file_uploader[0].set_value(("secret.txt", b"Priya: secret plans", "text/plain")).run(timeout=60)
    assert at.session_state["transcript"] == "Priya: secret plans"
    clear()[0].click().run(timeout=60)
    assert gone(), "the uploaded file is read again after clearing: st.file_uploader needs a new key"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    [r for r in at.radio if r.label == "Transcript source"][0].set_value("Paste").run(timeout=60)
    box = lambda: [t for t in at.text_area if t.label == "Meeting transcript"][0]
    box().input("Priya: secret plans")
    [b for b in at.button if b.label == "Use this transcript"][0].click().run(timeout=60)
    assert at.session_state["transcript"] == "Priya: secret plans"
    clear()[0].click().run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert gone() and not box().value, "the pasted text still stands in its field after clearing: st.text_area needs a new key"
