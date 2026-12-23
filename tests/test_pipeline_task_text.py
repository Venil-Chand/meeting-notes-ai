import pytest
from meeting_notes.pipeline import clean_notes
from meeting_notes.models import MeetingNotes


def test_clean_task_text_removes_owner_prefix():
    n = MeetingNotes(action_items=[{"task": "Priya to check the pricing page", "owner": "Priya"}])
    result = clean_notes(n, "")
    assert result.action_items[0].task == "Check the pricing page"


def test_clean_task_text_removes_owner_prefix_will():
    n = MeetingNotes(action_items=[{"task": "Priya will check the pricing page", "owner": "Priya"}])
    result = clean_notes(n, "")
    assert result.action_items[0].task == "Check the pricing page"


def test_clean_task_text_removes_owner_prefix_colon():
    n = MeetingNotes(action_items=[{"task": "Priya: check the pricing page", "owner": "Priya"}])
    result = clean_notes(n, "")
    assert result.action_items[0].task == "Check the pricing page"
