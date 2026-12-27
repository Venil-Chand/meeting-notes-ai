def test_t0207_08():
    import os
    from streamlit.testing.v1 import AppTest
    from meeting_notes.fake_client import FakeOllamaClient

    os.environ["MEETING_NOTES_FAKE_MODEL"] = "broken"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Priya: I'll check the pricing page by Friday."
    at.run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    [b for b in at.button if b.label == "Generate notes"][0].click().run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert "last_error" in at.session_state and at.session_state["last_error"], "a failed generation must store its message in st.session_state['last_error']"
    assert at.session_state["last_error"] in [e.value for e in at.error], [e.value for e in at.error]
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    [b for b in at.button if b.label == "Try again"][0].click().run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert not at.session_state["last_error"], "a click on Try again must run the generation again: the line if st.button('Generate notes', ...) needs the second condition or st.session_state.pop('try_again', False)"
    assert at.session_state["notes"].action_items
    assert not at.error and not [b for b in at.button if b.label == "Try again"]

    # Any other failure must be explained too, never shown as a stack trace.
    from meeting_notes.fake_client import FakeOllamaClient
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    def fail(*args, **kwargs):
        raise RuntimeError("disk full")
    original, FakeOllamaClient.chat_json = FakeOllamaClient.chat_json, fail
    try:
        at = AppTest.from_file(os.path.abspath("app.py"))
        at.session_state["transcript"] = "Alex: hello\nPriya: hi"
        at.run(timeout=60)
        [b for b in at.button if b.label == "Generate notes"][0].click().run(timeout=60)
        assert not (errors := [e.message for e in at.exception]), errors
        assert any("Something went wrong" in e.value for e in at.error), [e.value for e in at.error]
    finally:
        FakeOllamaClient.chat_json = original
