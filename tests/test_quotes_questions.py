from meeting_notes.quotes import verify_evidence
from meeting_notes.models import MeetingNotes


def test_verify_evidence_open_question_missing_quote():
    """Test that missing quotes in open questions are handled correctly."""
    t = "Alex: Should we keep the old logo?\nPriya: I'll check the pricing page by Friday."
    n = MeetingNotes(
        open_questions=[
            {"text": "Keep the old logo?", "quote": "Should we keep the old logo?"},
            {"text": "Who pays for the venue?", "quote": "Who is going to pay for the venue?"},
            {"text": "Undecided: redesign", "quote": ""}
        ],
        action_items=[
            {"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", 
             "quote": "I'll check the pricing page by Friday."}
        ]
    )
    
    out = verify_evidence(n, t)
    
    # First question has a quote that IS in the transcript (after normalization)
    assert [(q.text, q.quote) for q in out.open_questions] == [
        ("Keep the old logo?", "Should we keep the old logo?"),
        ("Who pays for the venue?", ""),
        ("Undecided: redesign", "")
    ]
    
    # Only warning should be about the missing quote
    assert out.warnings == ["Quote not found in the transcript for open question: Who pays for the venue?"]
    
    # Original notes should not be mutated
    assert n.open_questions[1].quote == "Who is going to pay for the venue?"


def test_verify_evidence_open_question_with_quote():
    """Test that open questions with valid quotes are preserved."""
    t = "Alex: Should we keep the old logo?\nPriya: I'll check the pricing page by Friday."
    n = MeetingNotes(
        open_questions=[
            {"text": "Keep the old logo?", "quote": "Should we keep the old logo?"},
            {"text": "Undecided: redesign", "quote": ""}
        ],
        action_items=[]
    )
    
    out = verify_evidence(n, t)
    
    assert [(q.text, q.quote) for q in out.open_questions] == [
        ("Keep the old logo?", "Should we keep the old logo?"),
        ("Undecided: redesign", "")
    ]
    
    assert out.warnings == []


def test_verify_evidence_open_question_empty_quote():
    """Test that open questions with empty quotes give no warning."""
    t = "Alex: Hello\nPriya: Hi"
    n = MeetingNotes(
        open_questions=[
            {"text": "Question one", "quote": ""},
            {"text": "Question two", "quote": ""}
        ],
        action_items=[]
    )
    
    out = verify_evidence(n, t)
    
    assert [(q.text, q.quote) for q in out.open_questions] == [
        ("Question one", ""),
        ("Question two", "")
    ]
    
    assert out.warnings == []
