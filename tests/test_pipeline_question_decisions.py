from meeting_notes.pipeline import clean_notes
from meeting_notes.models import MeetingNotes


def test_move_decision_ending_with_question_to_open_questions():
    """Test that decisions ending with '?' are moved to open_questions."""
    notes = MeetingNotes(decisions=[{"text": "Should we hire a designer?", "quote": "Should we hire a designer?"}])
    transcript = "Alex: Should we hire a designer?"
    
    cleaned = clean_notes(notes, transcript)
    
    # Check that the decision is no longer in decisions
    assert all(not d.text.endswith("?") for d in cleaned.decisions)
    
    # Check that the question is now in open_questions
    assert any(q.text == "Should we hire a designer?" for q in cleaned.open_questions)


def test_decision_without_question_mark_stays_in_decisions():
    """Test that decisions not ending with '?' stay in decisions."""
    notes = MeetingNotes(decisions=[{"text": "We should hire a designer.", "quote": "We should hire a designer."}])
    transcript = "Alex: We should hire a designer."
    
    cleaned = clean_notes(notes, transcript)
    
    # Check that the decision is still in decisions
    assert any(d.text == "We should hire a designer." for d in cleaned.decisions)
    
    # Check that it's not in open_questions
    assert not any(q.text == "We should hire a designer." for q in cleaned.open_questions)


def test_multiple_decisions_with_mixed_question_marks():
    """Test handling multiple decisions where some end with '?' and others don't."""
    notes = MeetingNotes(
        decisions=[
            {"text": "Should we start the project?", "quote": "Should we start the project?"},
            {"text": "We will finish by Friday.", "quote": "We will finish by Friday."},
            {"text": "Is this okay?", "quote": "Is this okay?"}
        ]
    )
    transcript = "Alex: Should we start the project? Bob: We will finish by Friday. Alex: Is this okay?"
    
    cleaned = clean_notes(notes, transcript)
    
    # Check that only questions are moved to open_questions
    assert len(cleaned.open_questions) == 2
    assert any(q.text == "Should we start the project?" for q in cleaned.open_questions)
    assert any(q.text == "Is this okay?" for q in cleaned.open_questions)
    
    # Check that non-question decision stays in decisions
    assert any(d.text == "We will finish by Friday." for d in cleaned.decisions)
