import os
from streamlit.testing.v1 import AppTest
from meeting_notes.render import format_duration

def test_format_duration():
    assert [format_duration(s) for s in (4.26, 75, 3600)] == ["4.3 s", "1 min 15 s", "60 min 0 s"]

def test_generation_info_added():
    src = open("app.py", encoding="utf-8").read()
    assert "generate_notes(" in src.partition("started = time.monotonic()")[2], "app.py needs the line started = time.monotonic() above the statement that calls generate_notes(; below that statement the time would always be 0.0 s"

def test_generation_info_displayed():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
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
