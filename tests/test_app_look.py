def test_t0211_22():
    import ast, os
    from streamlit.testing.v1 import AppTest
    from meeting_notes.look import page_style

    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"

    calls = [n for n in ast.walk(ast.parse(open("app.py", encoding="utf-8").read())) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "set_page_config"]
    assert len(calls) == 1, f"{len(calls)} calls of st.set_page_config; keep only the one directly above st.title and delete the other"
    given = {k.arg: k.value.value for k in calls[0].keywords}
    assert given == {"page_title": "Meeting Notes AI", "page_icon": ":material/ink_highlighter:", "layout": "wide"}, given

    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert page_style() in [h.value for h in at.get("html")], "app.py must load the style rules with st.html(page_style())"
    assert at.title[0].value == "Meeting Notes AI"
