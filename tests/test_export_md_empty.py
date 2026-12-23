from meeting_notes.export_md import notes_to_markdown
from meeting_notes.models import MeetingNotes


def test_empty_notes():
    assert notes_to_markdown(MeetingNotes()) == ("# Meeting notes\n\n## Summary\n\n_None recorded._\n\n"
                                                 "## Decisions\n\n_None recorded._\n\n"
                                                 "## Action items\n\n_None recorded._\n\n"
                                                 "## Open questions\n\n_None recorded._\n")


def test_empty_summary_only():
    notes = MeetingNotes(summary="Some summary text")
    result = notes_to_markdown(notes)
    assert "## Summary" in result
    assert "_None recorded._" not in result.split("## Summary")[1].split("\n\n")[0]


def test_all_sections_populated():
    from meeting_notes.models import Decision, ActionItem, OpenQuestion
    notes = MeetingNotes(
        summary="A brief summary",
        decisions=[Decision(text="We agreed on X", quote="Quote here")],
        action_items=[ActionItem(task="Do Y", owner="Alice", deadline="2025-01-01")],
        open_questions=[OpenQuestion(text="How about Z?", quote="Another quote")]
    )
    result = notes_to_markdown(notes)
    assert "_None recorded._" not in result
