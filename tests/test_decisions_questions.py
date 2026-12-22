from meeting_notes.decisions import undecided_questions
from meeting_notes.models import Decision


def test_undecided_questions_suggestion_deferral():
    qs = undecided_questions([
        Decision(text="Redesign the website", quote="Maybe we should redesign the website."),
        Decision(text="New logo", quote="Let's not change the logo."),
        Decision(text="Pricing", quote="We'll revisit pricing next week.")
    ])
    assert [(q.text, q.quote) for q in qs] == [
        ("Undecided: Redesign the website", "Maybe we should redesign the website."),
        ("Undecided: Pricing", "We'll revisit pricing next week.")
    ]


def test_undecided_questions_empty_removed():
    qs = undecided_questions([])
    assert len(qs) == 0


def test_undecided_questions_rejected_not_included():
    qs = undecided_questions([
        Decision(text="Logo", quote="Let's not change the logo.")
    ])
    assert len(qs) == 0
