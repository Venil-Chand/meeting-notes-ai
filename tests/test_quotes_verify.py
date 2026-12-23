import pytest
from meeting_notes.quotes import verify_evidence
from meeting_notes.models import MeetingNotes


def test_verify_evidence_removes_unsupported_decision():
    """Test that decisions without supporting quotes are removed."""
    transcript = 'Alex: "We agreed to launch on Tuesday."\nPriya: "I\'ll check the pricing page by Friday."'
    
    notes = MeetingNotes(
        decisions=[
            {"text": "Launch on Tuesday", "quote": "We agreed to launch on Tuesday."},
            {"text": "Hire two people", "quote": "We will hire two people."}
        ],
        action_items=[
            {"task": "Check the pricing page", "owner": "Priya", "quote": "I'll check the pricing page by Friday."},
            {"task": "Write the press release", "owner": "Alex", "quote": "I'll write the press release."},
            {"task": "Book a room", "owner": "Sam", "quote": ""}
        ]
    )
    
    out = verify_evidence(notes, transcript)
    
    assert [d.text for d in out.decisions] == ["Launch on Tuesday"]
    assert [a.task for a in out.action_items] == ["Check the pricing page", "Write the press release", "Book a room"]
    assert out.warnings == [
        "Removed a decision with no support in the transcript: Hire two people",
        "Quote not found in the transcript for action item: Write the press release",
        "No supporting quote for action item: Book a room"
    ]


def test_verify_evidence_keeps_supported_decision():
    """Test that decisions with supporting quotes are kept."""
    transcript = 'Alex: "We agreed to launch on Tuesday."\nPriya: "I\'ll check the pricing page by Friday."'
    
    notes = MeetingNotes(
        decisions=[
            {"text": "Launch on Tuesday", "quote": "We agreed to launch on Tuesday."}
        ],
        action_items=[]
    )
    
    out = verify_evidence(notes, transcript)
    
    assert len(out.decisions) == 1
    assert [d.text for d in out.decisions] == ["Launch on Tuesday"]
    assert out.warnings == []


def test_verify_evidence_does_not_mutate_original():
    """Test that verify_evidence returns a copy and doesn't mutate the original."""
    transcript = 'Alex: "We agreed to launch on Tuesday."'
    
    notes = MeetingNotes(
        decisions=[
            {"text": "Launch on Tuesday", "quote": "We agreed to launch on Tuesday."},
            {"text": "Hire two people", "quote": "We will hire two people."}
        ],
        action_items=[]
    )
    
    out = verify_evidence(notes, transcript)
    
    # Original should still have both decisions
    assert len(notes.decisions) == 2
    assert [d.text for d in notes.decisions] == ["Launch on Tuesday", "Hire two people"]
    
    # Output should only have one decision
    assert len(out.decisions) == 1
