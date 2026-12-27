import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"


def test_t0202_07():
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Priya: I'll check the pricing page by Friday."
    at.session_state["notes"] = MeetingNotes(action_items=[{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "I'll check the pricing page by Friday."}])
    at.run(timeout=60)
    field = lambda label: [t for t in at.text_input if t.label == label][0]
    assert field("Task 1").value == "Check the pricing page"
    def change(field, text):
        field().input(text).run(timeout=20)
        assert not (errors := [e.message for e in at.exception]), errors
    for label, text, stored in (("Owner 1", "Ana", "Ana"), ("Owner 1", "Sam", "Sam"), ("Owner 1", "Sam ", "Sam"), ("Deadline 1", "", "Not specified"),
                                ("Deadline 1", "", "Not specified"), ("Deadline 1", "Tuesday", "Tuesday"), ("Deadline 1", "Monday", "Monday")):
        change(lambda: field(label), text)
        item = at.session_state["notes"].action_items[0]
        value = item.owner if label == "Owner 1" else item.deadline
        assert value == stored, f"'{label}' was changed to '{text}', but '{value}' is stored: Streamlit loses every second change unless st.rerun() follows directly after storing"
    assert (item.task, item.quote) == ("Check the pricing page", "I'll check the pricing page by Friday.")
    def editor():
        import streamlit as st
        from meeting_notes.ui_edit import render_editor
        render_editor(st.session_state["notes"])
    alone = AppTest.from_function(editor)
    alone.session_state["notes"] = at.session_state["notes"]
    alone.run(timeout=60)
    assert any("I'll check the pricing page by Friday." in c.value for c in alone.caption), "the editor itself shows the quote below the fields of its action item"
    same = {"text": "Redesign the website", "quote": "Maybe we should redesign the website."}
    twice = AppTest.from_file(os.path.abspath("app.py"))
    twice.session_state["transcript"] = "Alex: Maybe we should redesign the website."
    twice.session_state["notes"] = MeetingNotes(decisions=[same], open_questions=[same, same], not_decided=[same, same], action_items=[{"task": "Redesign", "quote": same["quote"]}] * 2)
    twice.run(timeout=60)
    assert not (errors := [e.message for e in twice.exception]), errors
    import inspect
    import meeting_notes.ui_edit as ui_edit
    source = inspect.getsource(ui_edit)
    assert "update_action_item(" in source and " ActionItem(" not in source, "save an item with update_action_item(notes, i, t, o, d) and never with a new ActionItem(...), which loses every other field of the item"
