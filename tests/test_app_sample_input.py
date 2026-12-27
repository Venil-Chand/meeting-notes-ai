import os
from streamlit.testing.v1 import AppTest
from meeting_notes.inputs import describe_transcript
from meeting_notes.samples import SAMPLES


def test_use_sample_button_sets_session_state_and_shows_success():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    [r for r in at.radio if r.label == "Transcript source"][0].set_value("Try a sample").run()
    for name in (list(SAMPLES)[-1], "Pricing check-in"):
        [s for s in at.selectbox if s.label == "Sample transcript"][0].set_value(name).run()
        [b for b in at.button if b.label == "Use this sample"][0].click().run()
        assert not (errors := [e.message for e in at.exception]), errors
        assert at.session_state["transcript"] == SAMPLES[name].strip(), f"the button must use the sample chosen in the select box, here {name}"
        assert describe_transcript(SAMPLES[name].strip()) in [s.value for s in at.success], f"the message must describe the chosen sample, here {name}"


def test_ui_input_imports_get_sample():
    content = open("meeting_notes/ui_input.py", encoding="utf-8").read()
    assert "get_sample" in content, "the button gets the text with get_sample(name)"
