from meeting_notes.questions import reconcile_questions
from meeting_notes.models import MeetingNotes


def test_reconcile_questions_skip_question_with_reply_quote():
    """Test that a question is not added if its quote appears in the reply to it."""
    t = ("Omar: What about the old server, do we keep it?\nJon: I don't know yet. It depends on the hosting costs.\n"
         "Ana: Should we invite the sales team?\nMia: Not sure yet.\nSam: Who owns the budget review?")
    n = MeetingNotes(open_questions=[{"text": "Whether the old server will be kept", "quote": "I don't know yet. It depends on the hosting costs."}])
    out = [q.text for q in reconcile_questions(n, t).open_questions]
    assert out == ["Whether the old server will be kept", "Should we invite the sales team?", "Who owns the budget review?"]


def test_reconcile_questions_add_question_without_reply_quote():
    """Test that a question is added if no reply quote matches."""
    t = ("Omar: What about the old server, do we keep it?\nJon: We will keep it.\n"
         "Ana: Should we invite the sales team?\nMia: Not sure yet.")
    n = MeetingNotes(open_questions=[{"text": "Whether the old server will be kept", "quote": ""}])
    out = [q.text for q in reconcile_questions(n, t).open_questions]
    assert "What about the old server, do we keep it?" not in out
    assert "Should we invite the sales team?" in out


def test_reconcile_questions_add_question_no_existing_quote():
    """Test that a question is added when no existing question has a quote."""
    t = ("Omar: What about the old server, do we keep it?\nJon: We will keep it.\n"
         "Ana: Should we invite the sales team?\nMia: Not sure yet.")
    n = MeetingNotes(open_questions=[{"text": "Whether the old server will be kept", "quote": ""}])
    out = [q.text for q in reconcile_questions(n, t).open_questions]
    assert "What about the old server, do we keep it?" not in out
    assert "Should we invite the sales team?" in out
