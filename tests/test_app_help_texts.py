def test_t0211_01():
    import glob, os
    from streamlit.testing.v1 import AppTest
    from meeting_notes.models import MeetingNotes
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Priya: I'll check the pricing page by Friday."
    at.session_state["notes"] = MeetingNotes(action_items=[{"task": "a"}])
    def inputs():
        return [*at.text_area, *at.text_input, *at.selectbox, *at.radio, *at.number_input, *at.date_input]
    at.run(timeout=60)
    widgets = inputs()
    assert len(widgets) >= 6
    [r for r in at.radio if r.label == "Transcript source"][0].set_value("Paste").run(timeout=60)
    widgets += inputs()
    code = {p: open(p, encoding="utf-8").read() for p in ["app.py", *glob.glob("meeting_notes/ui_*.py")]}
    missing = {w.label: [p for p in code if repr(w.label) in code[p]] for w in widgets if not (w.help or "").strip()}
    assert not missing, f"add help='one short sentence' to these inputs, too: {missing}"
