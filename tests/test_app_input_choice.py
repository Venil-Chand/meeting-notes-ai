import os
from streamlit.testing.v1 import AppTest

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"


def test_sample_picker_visible_only_when_try_a_sample():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    sample = lambda: [w.label for w in [*at.selectbox, *at.button] if w.label in ("Sample transcript", "Use this sample", "Show example results")]
    radio = lambda: [r for r in at.radio if r.label == "Transcript source"][0]
    
    assert sorted(sample()) == ["Sample transcript", "Show example results", "Use this sample"], sample()
    
    for source in ("Paste", "Upload a file"):
        radio().set_value(source).run()
        assert not (errors := [e.message for e in at.exception]), errors
        assert sample() == [], (source, sample())
        assert "Generate notes" in [b.label for b in at.button]
    
    radio().set_value("Try a sample").run()
    assert len(sample()) == 3 and len(at.radio) == 1


def test_sample_picker_stays_visible_after_paste():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    sample = lambda: [w.label for w in [*at.selectbox, *at.button] if w.label in ("Sample transcript", "Use this sample", "Show example results")]
    radio = lambda: [r for r in at.radio if r.label == "Transcript source"][0]
    
    # Start with Try a sample
    radio().set_value("Try a sample").run()
    assert len(sample()) == 3
    
    # Switch to Paste - sample picker should disappear
    radio().set_value("Paste").run()
    assert sample() == []
    assert "Generate notes" in [b.label for b in at.button]


def test_sample_picker_stays_visible_after_upload():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    sample = lambda: [w.label for w in [*at.selectbox, *at.button] if w.label in ("Sample transcript", "Use this sample", "Show example results")]
    radio = lambda: [r for r in at.radio if r.label == "Transcript source"][0]
    
    # Start with Try a sample
    radio().set_value("Try a sample").run()
    assert len(sample()) == 3
    
    # Switch to Upload a file - sample picker should disappear
    radio().set_value("Upload a file").run()
    assert sample() == []
    assert "Generate notes" in [b.label for b in at.button]
