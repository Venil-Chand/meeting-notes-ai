from meeting_notes.quotes import verify_evidence
from meeting_notes.models import MeetingNotes


def test_open_question_with_missing_quote():
    t = "Alex: Should we keep the old logo?\nPriya: I'll check the pricing page by Friday."
    n = MeetingNotes(
        open_questions=[
            {"text": "Keep the old logo?", "quote": "Should we keep the old logo?"},
            {"text": "Who pays for the venue?", "quote": "Who is going to pay for the venue?"},
            {"text": "Undecided: redesign", "quote": ""}
        ],
        action_items=[
            {"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "I'll check the pricing page by Friday."}
        ]
    )
    out = verify_evidence(n, t)
    
    assert [(q.text, q.quote) for q in out.open_questions] == [
        ("Keep the old logo?", "Should we keep the old logo?"),
        ("Who pays for the venue?", ""),
        ("Undecided: redesign", "")
    ]
    assert out.warnings == ["Quote not found in the transcript for open question: Who pays for the venue?"], out.warnings
    assert n.open_questions[1].quote == "Who is going to pay for the venue?"


def test_open_question_with_empty_quote():
    t = "Alex: Hello.\nPriya: Hi."
    n = MeetingNotes(
        open_questions=[
            {"text": "Hello?", "quote": ""},
            {"text": "Hi?", "quote": ""}
        ]
    )
    out = verify_evidence(n, t)
    
    assert [(q.text, q.quote) for q in out.open_questions] == [("Hello?", ""), ("Hi?", "")]
    assert out.warnings == []


def test_open_question_with_found_quote():
    t = "Alex: Should we keep the old logo?\nPriya: Yes."
    n = MeetingNotes(
        open_questions=[
            {"text": "Keep the old logo?", "quote": "Should we keep the old logo?"}
        ]
    )
    out = verify_evidence(n, t)
    
    assert [(q.text, q.quote) for q in out.open_questions] == [("Keep the old logo?", "Should we keep the old logo?")]
    assert out.warnings == []


def test_open_question_with_missing_quote_different_text():
    t = "Alex: Hello.\nPriya: Hi."
    n = MeetingNotes(
        open_questions=[
            {"text": "Hello?", "quote": "Should we keep the old logo?"}
        ]
    )
    out = verify_evidence(n, t)
    
    assert [(q.text, q.quote) for q in out.open_questions] == [("Hello?", "")]
    assert out.warnings == ["Quote not found in the transcript for open question: Hello?"]
