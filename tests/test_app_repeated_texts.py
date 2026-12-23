import os
import re
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"


def test_render_editor_with_duplicate_text_in_lists():
    at = AppTest.from_file(os.path.abspath("app.py"))
    same = {"text": "Redesign the website", "quote": "Maybe we should redesign the website."}
    item = {"task": "Redesign the website", "quote": same["quote"]}
    at.session_state["transcript"] = "Alex: Maybe we should redesign the website."
    at.session_state["notes"] = MeetingNotes(
        summary="Redesign the website",
        decisions=[same, same],
        open_questions=[same, same],
        not_decided=[same, same],
        action_items=[item, item]
    )
    at.run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    labels = [w.label for w in [*at.text_area, *at.text_input] if w.label not in ("Transcript", "Meeting transcript")]
    assert len(labels) == len(set(labels)), labels
    extra = [l for l in labels if not re.fullmatch(r"Summary|Meeting title|(Decisions|Open questions) \(one per line\)|(Task|Owner|Deadline) \d+", l)]
    assert not extra, extra
    assert "Task 2" in labels and "Decisions (one per line)" in labels


def test_render_editor_with_unique_text_in_lists():
    at = AppTest.from_file(os.path.abspath("app.py"))
    same = {"text": "Redesign the website", "quote": "Maybe we should redesign the website."}
    item = {"task": "Redesign the website", "quote": same["quote"]}
    at.session_state["transcript"] = "Alex: Maybe we should redesign the website."
    at.session_state["notes"] = MeetingNotes(
        summary="Redesign the website",
        decisions=[same, {"text": "Another decision", "quote": ""}],
        open_questions=[same, {"text": "Another question", "quote": ""}],
        not_decided=[same, {"text": "Another undecided", "quote": ""}],
        action_items=[item, item]
    )
    at.run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    labels = [w.label for w in [*at.text_area, *at.text_input] if w.label not in ("Transcript", "Meeting transcript")]
    assert len(labels) == len(set(labels)), labels


def test_render_editor_with_empty_lists():
    at = AppTest.from_file(os.path.abspath("app.py"))
    same = {"text": "Redesign the website", "quote": "Maybe we should redesign the website."}
    item = {"task": "Redesign the website", "quote": same["quote"]}
    at.session_state["transcript"] = "Alex: Maybe we should redesign the website."
    at.session_state["notes"] = MeetingNotes(
        summary="Redesign the website",
        decisions=[],
        open_questions=[],
        not_decided=[],
        action_items=[item, item]
    )
    at.run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    labels = [w.label for w in [*at.text_area, *at.text_input] if w.label not in ("Transcript", "Meeting transcript")]
    assert len(labels) == len(set(labels)), labels
