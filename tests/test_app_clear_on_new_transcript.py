import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"

old = {
    "notes": MeetingNotes(summary="Old meeting notes."),
    "generated_notes": MeetingNotes(summary="Old."),
    "edited": True,
    "last_deleted": (0, "old item"),
    "last_error": "old error"
}


def page(source):
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Old: meeting"
    for key, value in old.items():
        at.session_state[key] = value
    at.run(timeout=60)
    [r for r in at.radio if r.label == "Transcript source"][0].set_value(source).run(timeout=60)
    assert at.session_state["notes"] == old["notes"], "choosing another way of input must not remove the notes yet"
    return at


def nothing_old(at):
    assert not (errors := [e.message for e in at.exception]), errors
    left = [key for key in old if key in at.session_state and at.session_state[key]]
    assert not left, f"a new transcript, but this is left of the old meeting: {left}"


press = lambda at, label: [b for b in at.button if b.label == label][0].click().run(timeout=60)


def test_clear_on_new_transcript_sample():
    at = page("Try a sample")
    press(at, "Use this sample")
    nothing_old(at)


def test_clear_on_new_transcript_paste():
    at = page("Paste")
    [t for t in at.text_area if t.label == "Meeting transcript"][0].input("Priya: new meeting")
    press(at, "Use this transcript")
    assert at.session_state["transcript"] == "Priya: new meeting"
    nothing_old(at)


def test_clear_on_new_transcript_upload():
    at = page("Upload a file")
    at.file_uploader[0].set_value(("new.txt", b"Priya: new meeting", "text/plain")).run(timeout=60)
    assert at.session_state["transcript"] == "Priya: new meeting"
    nothing_old(at)


def test_same_transcript_keeps_notes():
    at = page("Paste")
    at.text_area[0].input("Old: meeting")
    press(at, "Use this transcript")
    at.session_state["notes"] = old["notes"]
    at.run(timeout=60)
    assert at.session_state["notes"] == old["notes"], "the same transcript on the next run of the page must keep the notes"
