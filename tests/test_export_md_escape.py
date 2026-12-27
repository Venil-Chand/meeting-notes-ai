def test_t0204_04():
    from meeting_notes.export_md import notes_to_markdown
    from meeting_notes.models import MeetingNotes
    md = notes_to_markdown(MeetingNotes(action_items=[{"task": "*urgent* fix", "owner": "Priya"}]))
    assert "- **\\*urgent\\* fix** — Owner: Priya; Deadline: Not specified" in md
    assert notes_to_markdown(MeetingNotes(), title="Plan <draft>").startswith("# Plan &lt;draft&gt;\n"), "the title is typed by people and must be escaped, too"
