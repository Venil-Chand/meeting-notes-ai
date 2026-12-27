def test_t0207_10():
    import os
    from streamlit.testing.v1 import AppTest


    def generate(at):
        [b for b in at.button if b.label == "Generate notes"][0].click().run(timeout=60)
        assert not (errors := [e.message for e in at.exception]), errors
        return [e.value for e in at.error]


    os.environ["MEETING_NOTES_FAKE_MODEL"] = "broken"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Priya: I'll check the pricing page by Friday."
    at.run(timeout=60)
    shown = generate(at)
    assert "last_error" in at.session_state and at.session_state["last_error"], "a failed generation must store its message in st.session_state['last_error']"
    assert shown == [at.session_state["last_error"]] and "could not be read" in shown[0], f"the stored message is shown once: {shown}"
    at.run(timeout=60)
    assert [e.value for e in at.error] == shown, "the message stays when the page runs again"
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    assert generate(at) == [] and not at.session_state["last_error"], "a successful generation removes the message"
    assert at.session_state["notes"].action_items
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "broken"
    shown = generate(at)
    assert at.session_state["notes"] and shown == [at.session_state["last_error"]], f"with notes on the page the message is shown once too, not twice: {shown}"
