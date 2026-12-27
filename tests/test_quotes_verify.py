from meeting_notes.quotes import verify_evidence
from meeting_notes.models import MeetingNotes


def test_remove_unsupported_decision():
    """Test that a decision without supporting quote is removed and warning added."""
    t = 'Alex: "We agreed to launch on Tuesday."\nPriya: "I\'ll check the pricing page by Friday."'
    n = MeetingNotes(
        decisions=[
            {"text": "Launch on Tuesday", "quote": "We agreed to launch on Tuesday."},
            {"text": "Hire two people", "quote": "We will hire two people."}
        ],
        action_items=[],
        warnings=[]
    )
    out = verify_evidence(n, t)
    
    assert [d.text for d in out.decisions] == ["Launch on Tuesday"]
    assert out.warnings == ["Removed a decision with no support in the transcript: Hire two people"]


def test_flag_action_item_missing_quote():
    """Test that an action item without a quote gets a warning."""
    t = 'Alex: "We agreed to launch on Tuesday."\nPriya: "I\'ll check the pricing page by Friday."'
    n = MeetingNotes(
        decisions=[],
        action_items=[
            {"task": "Check the pricing page", "owner": "Priya", "quote": "I'll check the pricing page by Friday."},
            {"task": "Write the press release", "owner": "Alex", "quote": "I'll write the press release."},
            {"task": "Book a room", "owner": "Sam", "quote": ""}
        ],
        warnings=[]
    )
    out = verify_evidence(n, t)
    
    assert [a.task for a in out.action_items] == ["Check the pricing page", "Write the press release", "Book a room"]
    expected_warnings = [
        "Quote not found in the transcript for action item: Write the press release",
        "No supporting quote for action item: Book a room"
    ]
    assert out.warnings == expected_warnings


def test_combined_decisions_and_action_items():
    """Test combined scenario from acceptance check."""
    t = 'Alex: "We agreed to launch on Tuesday."\nPriya: "I\'ll check the pricing page by Friday."'
    n = MeetingNotes(
        decisions=[
            {"text": "Launch on Tuesday", "quote": "We agreed to launch on Tuesday."},
            {"text": "Hire two people", "quote": "We will hire two people."}
        ],
        action_items=[
            {"task": "Check the pricing page", "owner": "Priya", "quote": "I'll check the pricing page by Friday."},
            {"task": "Write the press release", "owner": "Alex", "quote": "I'll write the press release."},
            {"task": "Book a room", "owner": "Sam", "quote": ""}
        ],
        warnings=[]
    )
    out = verify_evidence(n, t)
    
    assert [d.text for d in out.decisions] == ["Launch on Tuesday"]
    assert [a.task for a in out.action_items] == ["Check the pricing page", "Write the press release", "Book a room"]
    expected_warnings = [
        "Removed a decision with no support in the transcript: Hire two people",
        "Quote not found in the transcript for action item: Write the press release",
        "No supporting quote for action item: Book a room"
    ]
    assert out.warnings == expected_warnings


def test_existing_warnings_preserved():
    """Test that existing warnings are preserved and new ones appended."""
    t = 'Alex: "We agreed to launch on Tuesday."\nPriya: "I\'ll check the pricing page by Friday."'
    n = MeetingNotes(
        decisions=[],
        action_items=[{"task": "Book a room", "owner": "Sam", "quote": ""}],
        warnings=["Earlier warning"]
    )
    out = verify_evidence(n, t)
    
    assert out.warnings == ["Earlier warning", "No supporting quote for action item: Book a room"]
