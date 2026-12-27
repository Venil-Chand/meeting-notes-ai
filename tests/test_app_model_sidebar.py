import os
from streamlit.testing.v1 import AppTest


def test_t0123_09():
    import os
    from streamlit.testing.v1 import AppTest
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    box = [s for s in at.sidebar.selectbox if s.label == "Ollama model"][0]
    assert list(box.options) == ["fake-model"] and box.value == "fake-model"
    t = [n for n in at.sidebar.number_input if n.label == "Timeout (seconds)"][0]
    assert t.value >= 120 and t.min == 10 and t.max == 900
    def page():
        import streamlit as st
        from meeting_notes.ui_sidebar import render_sidebar
        class Client:
            def list_models(self):
                return ["all-minilm:latest", "gemma4:e4b", "other:1b"]
        settings = render_sidebar(Client())
        st.text(str(settings["model"]))
    at = AppTest.from_function(page).run(timeout=60)
    box = [s for s in at.sidebar.selectbox if s.label == "Ollama model"][0]
    assert box.value == "gemma4:e4b" == at.text[0].value, f"an installed Gemma 4 is chosen wherever it stands in the list, not {box.value}"
    os.environ.pop("MEETING_NOTES_FAKE_MODEL", None)
    os.environ["MEETING_NOTES_OLLAMA_URL"] = "http://127.0.0.1:9"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert any("Ollama" in w.value for w in at.sidebar.warning), [w.value for w in at.sidebar.warning]
    os.environ.pop("MEETING_NOTES_OLLAMA_URL", None)
    import meeting_notes.clients as clients
    class Client:
        def list_models(self):
            return ["gemma4:e4b", "other:1b"]
    original, clients.make_client = clients.make_client, lambda *args, **kwargs: Client()
    try:
        at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
        for choice in ("other:1b", "gemma4:e4b", "other:1b"):
            boxes = lambda: [s for s in at.sidebar.selectbox if s.label == "Ollama model"]
            assert not (errors := [e.message for e in at.exception]), errors
            assert len(boxes()) == 1 and list(boxes()[0].options) == ["gemma4:e4b", "other:1b"], ("one box with the installed models, in every run", [b.options for b in boxes()])
            boxes()[0].set_value(choice).run()
            assert [b.value for b in boxes()] == [choice], f"{choice} was chosen, the page shows {[b.value for b in boxes()]}"
        assert len([n for n in at.sidebar.number_input if n.label == "Timeout (seconds)"]) == 1
    finally:
        clients.make_client = original
