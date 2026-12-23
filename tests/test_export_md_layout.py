from meeting_notes.export_md import notes_to_markdown
from meeting_notes.models import MeetingNotes


def test_basic_layout():
    n = MeetingNotes(
        summary="Pricing review.",
        decisions=[{"text": "Keep the price", "quote": "We keep it."}],
        action_items=[{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "I'll check the pricing page by Friday."}],
        open_questions=[{"text": "Redesign the website?"}]
    )
    expected = ("# Meeting notes\n\n## Summary\n\nPricing review.\n\n"
                "## Decisions\n\n- Keep the price\n  > We keep it.\n\n"
                "## Action items\n\n- **Check the pricing page** — Owner: Priya; Deadline: Friday\n  > I'll check the pricing page by Friday.\n\n"
                "## Open questions\n\n- Redesign the website?\n")
    assert notes_to_markdown(n) == expected


def test_custom_title():
    n = MeetingNotes(summary="Pricing review.", decisions=[], action_items=[], open_questions=[])
    result = notes_to_markdown(n, title="Pricing sync")
    assert result.startswith("# Pricing sync\n")


def test_empty_quotes_not_shown():
    n = MeetingNotes(
        summary="Test",
        decisions=[{"text": "Decision", "quote": ""}],
        action_items=[{"task": "Task", "owner": "Bob", "deadline": "Today", "quote": ""}],
        open_questions=[{"text": "Question", "quote": ""}]
    )
    result = notes_to_markdown(n)
    assert "  >" not in result
