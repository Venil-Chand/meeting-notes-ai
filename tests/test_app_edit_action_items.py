def test_t0202_07():
    import os
    from streamlit.testing.v1 import AppTest
    from meeting_notes.models import MeetingNotes
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Priya: I'll check the pricing page by Friday."
    at.session_state["notes"] = MeetingNotes(action_items=[{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "I'll check the pricing page by Friday."}])
    at.run(timeout=60)
    field = lambda label: [t for t in at.text_input if t.label == label][0]
    assert field("Task 1").value == "Check the pricing page"
    field("Owner 1").input("Sam").run()
    field("Deadline 1").input("Monday").run()
    assert not (errors := [e.message for e in at.exception]), errors
    item = at.session_state["notes"].action_items[0]
    assert (item.owner, item.deadline, item.quote) == ("Sam", "Monday", "I'll check the pricing page by Friday.")
    assert any("I'll check the pricing page by Friday." in c.value for c in at.caption)
