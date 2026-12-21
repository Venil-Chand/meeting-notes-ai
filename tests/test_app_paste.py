import os
from streamlit.testing.v1 import AppTest


def test_paste_transcript_validation():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    
    radio = [r for r in at.radio if r.label == "Transcript source"][0]
    assert list(radio.options) == ["Paste", "Upload a file", "Try a sample"] and radio.value == "Try a sample"
    
    radio.set_value("Paste").run()
    box = [t for t in at.text_area if t.label == "Meeting transcript"][0]
    use = lambda: [b for b in at.button if b.label == "Use this transcript"][0].click().run()
    
    box.input("   ").run()
    use()
    assert at.error and at.error[0].value == "Paste or upload a transcript first."
    
    box.input("Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday.").run()
    use()
    assert at.session_state["transcript"].startswith("Alex: Maybe")
    assert any(s.value.startswith("Transcript ready: ") for s in at.success)
