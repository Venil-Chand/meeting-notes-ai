from meeting_notes.reconcile import dedupe_notes
from meeting_notes.models import MeetingNotes


def test_dedupe_decisions_lowercase_variant():
    notes = MeetingNotes(decisions=[{"text": "Launch on Tuesday"}, {"text": "launch on tuesday."}])
    out = dedupe_notes(notes)
    assert [d.text for d in out.decisions] == ["Launch on Tuesday"]


def test_dedupe_decisions_punctuation_variant():
    notes = MeetingNotes(decisions=[{"text": "Keep the logo"}, {"text": "Keep the logo!"}])
    out = dedupe_notes(notes)
    assert [d.text for d in out.decisions] == ["Keep the logo"]


def test_dedupe_open_questions_space_variant():
    notes = MeetingNotes(open_questions=[{"text": "Who owns QA?"}, {"text": "who owns  QA"}])
    out = dedupe_notes(notes)
    assert [q.text for q in out.open_questions] == ["Who owns QA?"]


def test_dedupe_keeps_first():
    notes = MeetingNotes(decisions=[{"text": "First"}, {"text": "first."}, {"text": "FIRST"}])
    out = dedupe_notes(notes)
    assert [d.text for d in out.decisions] == ["First"]
