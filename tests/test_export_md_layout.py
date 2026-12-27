from meeting_notes.export_md import notes_to_markdown
from meeting_notes.models import MeetingNotes


def test_notes_to_markdown_full_layout():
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
    got = notes_to_markdown(n)
    assert got == expected


def test_notes_to_markdown_custom_title():
    n = MeetingNotes(
        summary="Pricing review.",
        decisions=[{"text": "Keep the price", "quote": "We keep it."}],
        action_items=[{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "I'll check the pricing page by Friday."}],
        open_questions=[{"text": "Redesign the website?"}]
    )
    got = notes_to_markdown(n, title="Pricing sync")
    assert got.startswith("# Pricing sync\n")


def test_notes_to_markdown_empty_quotes():
    n = MeetingNotes(
        summary="Empty quotes test.",
        decisions=[{"text": "No quote decision"}],
        action_items=[{"task": "No quote task", "owner": "Alice", "deadline": "Tomorrow"}],
        open_questions=[{"text": "No quote question"}]
    )
    got = notes_to_markdown(n)
    assert "  >" not in got
