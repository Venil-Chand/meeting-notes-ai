def test_t0214_07():
    import os
    from streamlit.testing.v1 import AppTest
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    exp = [e for e in at.sidebar.expander if e.label == "About"]
    assert exp
    text = " ".join(m.value for m in list(exp[0].markdown) + list(exp[0].caption))
    assert "1.0.0" in text and "fake-model" in text and "stay on this computer" in text
    def page():
        from meeting_notes.ui_sidebar import render_sidebar
        class Empty:
            def list_models(self):
                return []
        render_sidebar(Empty())
    at = AppTest.from_function(page).run(timeout=60)
    text = " ".join(m.value for e in at.sidebar.expander if e.label == "About" for m in list(e.markdown) + list(e.caption))
    assert "none selected" in text and "None" not in text, text
    def page():
        from meeting_notes.ui_sidebar import render_sidebar
        class Two:
            def list_models(self):
                return ["gemma4:e4b", "qwen3.5:9b"]
        render_sidebar(Two())
    at = AppTest.from_function(page).run(timeout=60)
    box = [b for b in at.sidebar.selectbox if "gemma4:e4b" in b.options][0]
    other = [m for m in box.options if m != box.value][0]
    box.set_value(other).run(timeout=60)
    text = " ".join(m.value for e in at.sidebar.expander if e.label == "About" for m in list(e.markdown) + list(e.caption))
    assert other in text, f"after {other} is picked in the select box, the About box must name it: {text}"
