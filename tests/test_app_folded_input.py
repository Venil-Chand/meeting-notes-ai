def test_t0211_24():
    import os
    from streamlit.testing.v1 import AppTest
    from meeting_notes.models import MeetingNotes
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    def fold(at):
        found = [e for e in at.main.get("expander") if e.label == "Transcript"]
        assert len(found) == 1, [e.label for e in at.main.get("expander")]
        return found[0]
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    box = fold(at)
    assert box.proto.expanded, "open while there are no notes"
    offered = lambda: "Show example results" in [b.label for b in at.button]
    assert offered(), "the example stays on offer while there are no notes"
    assert [r.label for r in box.radio] == ["Transcript source"] and "Use this sample" in [b.label for b in box.button], "the input stands inside the expander"
    assert "Generate notes" in [b.label for b in at.button] and "Generate notes" not in [b.label for b in box.button]
    at.session_state["transcript"] = "Priya: Hi."
    at.session_state["notes"] = MeetingNotes(summary="Prices.")
    at.run(timeout=60)
    assert not fold(at).proto.expanded, "folded once notes exist"
    assert not offered(), "'Show example results' disappears once notes exist"
    [r for r in at.radio if r.label == "Transcript source"][0].set_value("Paste").run(timeout=60)
    assert [t for t in at.text_area if t.label == "Meeting transcript"], "the input still works"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Priya: I'll check the pricing page by Friday."
    at.run(timeout=60)
    [b for b in at.button if b.label == "Generate notes"][0].click().run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert not at.error, f"the app shows an error after 'Generate notes': {[e.value for e in at.error]}"
    assert at.session_state["notes"].action_items and not fold(at).proto.expanded, "folded directly after generating: draw the page again with st.rerun() once the new notes are stored"
