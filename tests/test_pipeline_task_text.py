from meeting_notes.pipeline import clean_notes
from meeting_notes.models import MeetingNotes


def test_clean_task_text_removes_owner_prefix():
    n = MeetingNotes(action_items=[{"task": "Priya to check the pricing page", "owner": "Priya"}])
    assert clean_notes(n, "").action_items[0].task == "Check the pricing page"


def test_clean_task_text_removes_will_prefix():
    n = MeetingNotes(action_items=[{"task": "Priya will review the code", "owner": "Priya"}])
    assert clean_notes(n, "").action_items[0].task == "Review the code"


def test_clean_task_text_removes_colon_prefix():
    n = MeetingNotes(action_items=[{"task": "Priya: update the docs", "owner": "Priya"}])
    assert clean_notes(n, "").action_items[0].task == "Update the docs"
