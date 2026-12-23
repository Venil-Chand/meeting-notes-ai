def test_t0203_11():
    import os
    from streamlit.testing.v1 import AppTest
    from meeting_notes.models import MeetingNotes
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hi"
    at.session_state["notes"] = MeetingNotes(action_items=[{"task": "a"}, {"task": "b"}])
    at.run(timeout=60)
    moves = lambda: sorted(b.label for b in at.button if b.label.startswith("Move action item"))
    assert moves() == ["Move action item 1 down", "Move action item 2 up"], moves()
    [b for b in at.button if b.label == "Move action item 2 up"][0].click().run()
    assert [a.task for a in at.session_state["notes"].action_items] == ["b", "a"]
    [b for b in at.button if b.label == "Move action item 1 down"][0].click().run()
    assert [a.task for a in at.session_state["notes"].action_items] == ["a", "b"]
