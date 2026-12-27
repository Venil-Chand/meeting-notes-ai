def test_t0204_02():
    from meeting_notes.export_md import notes_to_markdown
    from meeting_notes.models import MeetingNotes
    assert notes_to_markdown(MeetingNotes()) == ("# Meeting notes\n\n## Summary\n\n_None recorded._\n\n## Decisions\n\n_None recorded._\n\n"
                                                "## Action items\n\n_None recorded._\n\n## Open questions\n\n_None recorded._\n")
