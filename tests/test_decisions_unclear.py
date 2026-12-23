from meeting_notes.pipeline import clean_notes
from meeting_notes.models import MeetingNotes


def test_keep_decision_with_unclear_quote():
    t = ("Jon: We could move the database on Saturday night.\nOmar: Right, Saturday night it is.\nAlex: Maybe we should redesign the website.\n"
         "Priya: I'll check the pricing page by Friday.")
    n = MeetingNotes(decisions=[{"text": "Move the database on Saturday night", "quote": "Right, Saturday night it is."},
                                {"text": "Redesign the website", "quote": "Maybe we should redesign the website."},
                                {"text": "Check the pricing page", "quote": "I'll check the pricing page by Friday."},
                                {"text": "Keep the current price", "quote": ""}])
    out = clean_notes(n, t)
    assert [d.text for d in out.decisions] == ["Move the database on Saturday night"], [d.text for d in out.decisions]
    assert [d.text for d in out.not_decided] == ["Redesign the website", "Check the pricing page", "Keep the current price"]
    assert "Please check this decision, its quote does not clearly confirm it: Move the database on Saturday night" in out.warnings, out.warnings


def test_keep_decision_with_clear_quote():
    agreed = clean_notes(MeetingNotes(decisions=[{"text": "Launch on Tuesday", "quote": "We agreed to launch on Tuesday."}]), "Alex: We agreed to launch on Tuesday.")
    assert [d.text for d in agreed.decisions] == ["Launch on Tuesday"] and not agreed.warnings, agreed.warnings


def test_keep_decision_with_empty_quote():
    n = MeetingNotes(decisions=[{"text": "Some decision", "quote": ""}])
    out = clean_notes(n, "")
    assert [d.text for d in out.decisions] == []
    assert [d.text for d in out.not_decided] == ["Some decision"]
