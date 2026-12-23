from meeting_notes.export_md import notes_to_markdown
from meeting_notes.models import MeetingNotes


def test_t0204_04():
    from meeting_notes.export_md import notes_to_markdown
    from meeting_notes.models import MeetingNotes
    md = notes_to_markdown(MeetingNotes(action_items=[{"task": "*urgent* fix", "owner": "Priya"}]))
    assert "- **\\*urgent\\* fix** — Owner: Priya; Deadline: Not specified" in md
