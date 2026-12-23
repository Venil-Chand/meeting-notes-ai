import os
from streamlit.testing.v1 import AppTest

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"


def test_generation_info_shown_after_run():
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Priya: I'll check the pricing page by Friday."
    at.run(timeout=60)
    assert not [c for c in at.caption if c.value.startswith("Generated with")]
    [b for b in at.button if b.label == "Generate notes"][0].click().run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    for _ in range(2):
        info = [c.value for c in at.caption if c.value.startswith("Generated with fake-model in ")]
        assert len(info) == 1 and info[0].endswith("s."), [c.value for c in at.caption]
        at.run(timeout=60)
