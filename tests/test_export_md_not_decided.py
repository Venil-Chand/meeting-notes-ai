from meeting_notes.export_md import notes_to_markdown
from meeting_notes.models import MeetingNotes


def test_proposals_not_decided_section_appears():
    md = notes_to_markdown(MeetingNotes(not_decided=[{"text": "Redesign the website", "quote": "Maybe we should redesign the website."}]))
    assert "## Decisions\n\n_None recorded._\n\n## Proposals not decided\n\n- Redesign the website\n  > Maybe we should redesign the website.\n\n## Action items" in md


def test_proposals_not_decided_section_absent_when_empty():
    md = notes_to_markdown(MeetingNotes())
    assert "Proposals not decided" not in md


def test_proposals_not_decided_section_absent_when_field_missing():
    class OldNotes:
        summary = ""
        decisions = []
        action_items = []
        open_questions = []

    md = notes_to_markdown(OldNotes())
    assert "Proposals not decided" not in md
