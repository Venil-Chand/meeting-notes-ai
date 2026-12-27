def test_t0202_09():
    import inspect
    from meeting_notes.ui_edit import render_editor
    from meeting_notes.models import MeetingNotes
    import os
    from streamlit.testing.v1 import AppTest

    label = "Reset to generated notes"
    assert label in inspect.getsource(render_editor), "the 'Reset to generated notes' button must be in render_editor"
    assert label not in open("app.py", encoding="utf-8").read(), "the 'Reset to generated notes' button must not be in app.py"

    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hi"
    at.session_state["notes"] = MeetingNotes(summary="Edited.")
    at.session_state["generated_notes"] = MeetingNotes(summary="Original.")
    at.run(timeout=60)
    buttons = [b for b in at.button if b.label == "Reset to generated notes"]
    assert len(buttons) == 1, f"Expected one 'Reset to generated notes' button, found {len(buttons)}"
    buttons[0].click().run()
    assert not (errors := [e.message for e in at.exception]), errors
    assert at.session_state["notes"].summary == "Original.", "the summary must be restored to the original value"
    assert [t.value for t in at.text_area if t.label == "Summary"] == ["Original."], "the field shows the generated text again"
