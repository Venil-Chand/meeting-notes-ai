import pytest
from meeting_notes.models import MeetingNotes, ActionItem


def test_empty_meeting_notes():
    empty = MeetingNotes()
    assert (empty.summary, empty.decisions, empty.action_items, empty.open_questions) == ("", [], [], [])


def test_meeting_notes_with_data():
    n = MeetingNotes(
        summary=" Pricing review. ",
        action_items=[{"task": "Check the pricing page", "owner": "Priya"}],
        decisions=[{"text": "Keep the price", "quote": "We keep it."}],
        open_questions=[{"text": "Redesign?"}]
    )
    assert n.summary == "Pricing review."
    assert isinstance(n.action_items[0], ActionItem) and n.action_items[0].deadline == "Not specified"
    assert n.model_dump()["open_questions"] == [{"text": "Redesign?", "quote": ""}]


def test_meeting_notes_none_summary():
    n = MeetingNotes(summary=None, action_items=[], decisions=[], open_questions=[])
    assert n.summary == ""


def test_meeting_notes_empty_string_summary():
    n = MeetingNotes(summary="", action_items=[], decisions=[], open_questions=[])
    assert n.summary == ""
