import os
from meeting_notes.samples import sample_names
from meeting_notes.samples import SAMPLES
from streamlit.testing.v1 import AppTest

def test_app_page():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert at.title[0].value == "Meeting Notes AI"
    assert "your computer" in " ".join(c.value for c in at.caption), [c.value for c in at.caption]
    box = [s for s in at.selectbox if s.label == "Sample transcript"][0]
    assert list(box.options) == sample_names()
    area = [t for t in at.text_area if t.value == SAMPLES["Pricing check-in"]]
    assert area and area[0].disabled, "the transcript of the sample is shown read-only"
    if len(sample_names()) > 1:
        box.set_value(sample_names()[1]).run()
        assert SAMPLES[sample_names()[1]] in [t.value for t in at.text_area]
