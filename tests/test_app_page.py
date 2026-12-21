import os
from streamlit.testing.v1 import AppTest
from meeting_notes.samples import sample_names, SAMPLES


def test_app_page_title_and_caption():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert at.title[0].value == "Meeting Notes AI"
    caption_text = " ".join(c.value for c in at.caption)
    assert "your computer" in caption_text


def test_app_page_selectbox_options():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    box = [s for s in at.selectbox if s.label == "Sample transcript"][0]
    assert list(box.options) == sample_names()


def test_app_page_text_area_initial_value():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    text_areas = [t for t in at.text_area]
    assert len(text_areas) == 1
    assert SAMPLES["Pricing check-in"] in [t.value for t in text_areas]


def test_app_page_text_area_changes_with_selection():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    box = [s for s in at.selectbox if s.label == "Sample transcript"][0]
    
    # Check initial state
    text_areas = [t for t in at.text_area]
    assert len(text_areas) == 1
    assert SAMPLES["Pricing check-in"] in [t.value for t in text_areas]
    
    # Change selection if there are multiple samples
    if len(sample_names()) > 1:
        box.set_value(sample_names()[1]).run()
        text_areas = [t for t in at.text_area]
        assert SAMPLES[sample_names()[1]] in [t.value for t in text_areas]
