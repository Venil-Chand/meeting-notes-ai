def test_t0205_07():
    import os
    from streamlit.testing.v1 import AppTest
    from meeting_notes.models import MeetingNotes
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hi"
    at.session_state["notes"] = MeetingNotes(action_items=[{"task": "a"}])
    at.run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert "Download action items (CSV)" in [b.proto.label for b in at.get("download_button")]
