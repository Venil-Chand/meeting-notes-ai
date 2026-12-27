import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"


def test_edited_flag_not_shown_without_generated():
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hi"
    at.session_state["notes"] = MeetingNotes(summary="Draft.")
    at.run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    said = lambda: [c.value for c in at.caption].count("You changed these notes.")
    assert said() == 0, "there is no generated copy to compare with"


def test_edited_flag_not_shown_if_no_change():
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hi"
    at.session_state["notes"] = MeetingNotes(summary="Draft.")
    at.run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    said = lambda: [c.value for c in at.caption].count("You changed these notes.")
    at.session_state["generated_notes"] = at.session_state["notes"].model_copy(deep=True)
    at.run(timeout=60)
    assert said() == 0, "nothing was changed yet"


def test_edited_flag_shown_after_change():
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hi"
    at.session_state["notes"] = MeetingNotes(summary="Draft.")
    at.run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    at.session_state["generated_notes"] = at.session_state["notes"].model_copy(deep=True)
    at.run(timeout=60)
    said = lambda: [c.value for c in at.caption].count("You changed these notes.")
    assert said() == 0, "the summary was not changed yet"
    [t for t in at.text_area if t.label == "Summary"][0].input("Changed.").run(timeout=60)
    at.run(timeout=60)
    assert said() == 1, "the summary was changed"


def test_edited_flag_gone_after_reset():
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hi"
    at.session_state["notes"] = MeetingNotes(summary="Draft.")
    at.run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    at.session_state["generated_notes"] = at.session_state["notes"].model_copy(deep=True)
    at.run(timeout=60)
    said = lambda: [c.value for c in at.caption].count("You changed these notes.")
    assert said() == 0, "nothing was changed yet"
    [t for t in at.text_area if t.label == "Summary"][0].input("Changed.").run(timeout=60)
    at.run(timeout=60)
    assert said() == 1, "the summary was changed"
    [b for b in at.button if b.label == "Reset to generated notes"][0].click().run(timeout=60)
    at.run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert said() == 0, "after Reset the notes are the generated ones again"
