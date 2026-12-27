from meeting_notes.export_md import notes_to_markdown
from meeting_notes.models import MeetingNotes


def test_proposals_not_agreed_shown_when_not_decided_present():
    notes = MeetingNotes(
        not_decided=[{"text": "Redesign the website", "quote": "Maybe we should redesign the website."}]
    )
    md = notes_to_markdown(notes)
    assert "## Proposals not agreed" in md
    assert "- Redesign the website" in md
    assert "> Maybe we should redesign the website." in md


def test_proposals_not_agreed_hidden_when_not_decided_empty():
    notes = MeetingNotes(not_decided=[])
    md = notes_to_markdown(notes)
    assert "## Proposals not agreed" not in md


def test_proposals_not_agreed_hidden_when_not_decided_field_missing():
    # Simulate old version of MeetingNotes without not_decided field
    class OldMeetingNotes:
        def __init__(self):
            self.summary = ""
            self.decisions = []
            self.action_items = []
            self.open_questions = []

    notes = OldMeetingNotes()
    md = notes_to_markdown(notes)
    assert "## Proposals not agreed" not in md


def test_proposals_not_agreed_shown_with_multiple_items():
    notes = MeetingNotes(
        not_decided=[
            {"text": "First proposal", "quote": "We should try first."},
            {"text": "Second proposal", "quote": "We should try second."}
        ]
    )
    md = notes_to_markdown(notes)
    assert "## Proposals not agreed" in md
    assert "- First proposal" in md
    assert "- Second proposal" in md
