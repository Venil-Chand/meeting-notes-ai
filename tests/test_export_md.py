from meeting_notes.export_md import notes_to_markdown

def test_notes_to_markdown():
    md = notes_to_markdown("Pricing review.", [], [{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "I'll check the pricing page by Friday."}], ["Redesign the website?"])
    assert "## Summary" in md
    assert "## Decisions" in md
    assert "## Action items" in md
    assert "## Open questions" in md
    assert md.index("## Decisions") < md.index("_None_") < md.index("## Action items")
    assert "Priya" in md and "Friday" in md and "Redesign the website?" in md
