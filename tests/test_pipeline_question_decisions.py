from meeting_notes.pipeline import clean_notes
from meeting_notes.models import MeetingNotes


def test_clean_notes_moves_question_decision_to_open_questions():
    notes = MeetingNotes(decisions=[{"text": "Should we hire a designer?", "quote": "Should we hire a designer?"}])
    out = clean_notes(notes, "Alex: Should we hire a designer?")
    
    assert all(not d.text.endswith("?") for d in out.decisions)
    assert any(q.text == "Should we hire a designer?" for q in out.open_questions)


def test_clean_notes_keeps_non_question_decisions_in_decisions():
    notes = MeetingNotes(decisions=[{"text": "We will hire a senior developer.", "quote": "We will hire a senior developer."}])
    out = clean_notes(notes, "Alex: We will hire a senior developer.")
    
    assert len(out.decisions) == 1
    assert out.decisions[0].text == "We will hire a senior developer."
    assert len(out.open_questions) == 0


def test_clean_notes_handles_multiple_decisions_with_mixed_types():
    notes = MeetingNotes(decisions=[
        {"text": "Should we start the project?", "quote": "Should we start the project?"},
        {"text": "We will use Python.", "quote": "We will use Python."},
        {"text": "Is this urgent?", "quote": "Is this urgent?"}
    ])
    out = clean_notes(notes, "Alex: Should we start the project? We will use Python. Is this urgent?")
    
    assert len(out.decisions) == 1
    assert out.decisions[0].text == "We will use Python."
    assert len(out.open_questions) == 2
    question_texts = [q.text for q in out.open_questions]
    assert "Should we start the project?" in question_texts
    assert "Is this urgent?" in question_texts
