import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"

def test_action_items_rendered_in_one_row():
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: Hello"
    at.session_state["notes"] = MeetingNotes(
        summary="S",
        action_items=[
            {"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday"},
            {"task": "Book a room", "owner": "Sam"}
        ]
    )
    at.run(timeout=60)
    
    assert not (errors := [e.message for e in at.exception]), errors
    
    rows = [[t.label for t in c.text_input] for c in at.columns if len(c.text_input)]
    assert rows == [["Task 1"], ["Owner 1"], ["Deadline 1"], ["Task 2"], ["Owner 2"], ["Deadline 2"]], rows
    
    [t for t in at.text_input if t.label == "Owner 2"][0].set_value("Ana").run(timeout=60)
    assert [a.owner for a in at.session_state["notes"].action_items] == ["Priya", "Ana"]
