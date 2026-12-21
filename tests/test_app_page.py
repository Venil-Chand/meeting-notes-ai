import os
from streamlit.testing.v1 import AppTest

from meeting_notes.samples import sample_names, SAMPLES


def test_app_title_and_caption():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert at.title[0].value == "Meeting Notes AI"
    caption_text = " ".join(c.value for c in at.caption)
    assert "your computer" in caption_text


def test_app_selectbox_options():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    box = [s for s in at.selectbox if s.label == "Sample transcript"][0]
    assert list(box.options) == sample_names()


def test_app_text_area_initial_value():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert SAMPLES["Pricing check-in"] in [t.value for t in at.text_area]


def test_app_text_area_changes_with_selection():
    if len(sample_names()) > 1:
        at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
        box = [s for s in at.selectbox if s.label == "Sample transcript"][0]
        box.set_value(sample_names()[1]).run()
        assert SAMPLES[sample_names()[1]] in [t.value for t in at.text_area]
    else:
        # Skip if only one sample exists
        pass
