def test_t0211_26():
    import ast, os
    from streamlit.testing.v1 import AppTest
    source = open("app.py", encoding="utf-8").read()
    windows = [f for f in ast.walk(ast.parse(source)) if isinstance(f, ast.FunctionDef) and any("dialog" in ast.unparse(d) for d in f.decorator_list)]
    assert len(windows) == 1, "one function has the decorator @st.dialog('Generating notes', dismissible=False)"
    assert "dismissible=False" in ast.unparse(windows[0].decorator_list[0]), "a click beside the window must not close it: dismissible=False"
    assert "generate_notes(" in ast.unparse(windows[0]), "generate_notes must be called inside the window's function"
    assert source.count("generate_notes(") == 1, "generate_notes( stands twice in app.py: delete the old lines below run_generation(settings['model'], settings['timeout']) in the button's block, from with st.spinner( to the end of except"
    assert "st.empty()" in ast.unparse(windows[0]), "the progress bar, st.empty(), must stand inside the window's function; outside, the bar of a long meeting appears behind the window"
    def generate(at, model):
        os.environ["MEETING_NOTES_FAKE_MODEL"] = model
        [b for b in at.button if b.label == "Generate notes"][0].click().run(timeout=60)
        assert not (errors := [e.message for e in at.exception]), errors
        assert not at.get("dialog"), "the window must close when the work is done: st.rerun() as the last line of its function"
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Priya: I'll check the pricing page by Friday."
    at.run(timeout=60)
    assert not at.get("dialog"), "without a click there is no window"
    generate(at, "broken")
    assert "last_error" in at.session_state and [e.value for e in at.error] == [at.session_state["last_error"]], "after a failure the page shows the stored message"
    generate(at, "1")
    assert at.session_state["notes"].action_items and not at.error, "the notes are stored"
    assert [t for t in at.text_area if t.label == "Summary"], "the page shows the new notes"
    [t for t in at.text_area if t.label == "Summary"][0].input("My careful edit.").run(timeout=60)
    generate(at, "1")
    assert at.session_state["notes"].summary == "My careful edit.", "the question about 'Replace my edits' must stay in the button's block"
