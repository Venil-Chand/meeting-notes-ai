def test_t0121_06():
    import os
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(os.path.abspath("app.py"))
    os.environ['MEETING_NOTES_FAKE_MODEL'] = '1'
    at.run(timeout=60)

    radio = [r for r in at.radio if r.label == "Transcript source"][0]
    assert list(radio.options) == ["Paste", "Upload a file", "Try a sample"] and radio.value == "Try a sample"

    radio.set_value("Paste").run()
    assert len(at.get("form")) >= 1, "the paste field sits inside an st.form"

    box = lambda: [t for t in at.text_area if t.label == "Meeting transcript"][0]
    use = lambda: [b for b in at.button if b.label == "Use this transcript"][0].click().run()

    box().input("   ")
    use()
    assert at.error and at.error[0].value == "Paste or upload a transcript first."

    box().input("Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday.")
    use()
    assert at.session_state["transcript"].startswith("Alex: Maybe")
    assert any(s.value.startswith("Transcript ready: ") for s in at.success)
