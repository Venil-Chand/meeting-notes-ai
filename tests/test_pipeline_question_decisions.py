from meeting_notes.pipeline import clean_notes
from meeting_notes.models import MeetingNotes, OpenQuestion


def test_clean_notes_moves_decision_ending_with_question_mark_to_open_questions():
    """Decisions ending with '?' should be moved to open_questions."""
    notes = MeetingNotes(decisions=[{"text": "Should we hire a designer?", "quote": "Should we hire a designer?"}])
    transcript = "Alex: Should we hire a designer?"
    
    out = clean_notes(notes, transcript)
    
    assert all(not d.text.endswith("?") for d in out.decisions)
    assert any(q.text == "Should we hire a designer?" for q in out.open_questions)


def test_clean_notes_keeps_decision_without_question_mark_in_decisions():
    """Decisions not ending with '?' should remain in decisions."""
    notes = MeetingNotes(decisions=[{"text": "We decided to hire the candidate.", "quote": "We decided to hire the candidate."}])
    transcript = "Alex: We decided to hire the candidate."
    
    out = clean_notes(notes, transcript)
    
    assert len(out.decisions) == 1
    assert out.decisions[0].text == "We decided to hire the candidate."


def test_clean_notes_handles_multiple_decisions_with_mixed_question_marks():
    """Multiple decisions with mixed question marks should be handled correctly."""
    notes = MeetingNotes(
        decisions=[
            {"text": "Should we start the project?", "quote": "Should we start the project?"},
            {"text": "We will launch next week.", "quote": "We will launch next week."},
            {"text": "Is this a good time?", "quote": "Is this a good time?"}
        ]
    )
    transcript = "Alex: Should we start the project? Alex: We will launch next week. Alex: Is this a good time?"
    
    out = clean_notes(notes, transcript)
    
    assert len(out.decisions) == 1
    assert out.decisions[0].text == "We will launch next week."
    assert len(out.open_questions) == 2
    question_texts = [q.text for q in out.open_questions]
    assert "Should we start the project?" in question_texts
    assert "Is this a good time?" in question_texts
