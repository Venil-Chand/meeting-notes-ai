from evaluation.cases import load_cases
from meeting_notes.samples import SAMPLES


def test_pricing_case_exists():
    cases = load_cases()
    assert any(c.name == "pricing" for c in cases)


def test_pricing_content():
    cases = load_cases()
    pricing = next(c for c in cases if c.name == "pricing")
    assert pricing.transcript.strip() == SAMPLES["Pricing check-in"].strip()
    assert pricing.decisions == []
    assert [(a.owner, a.deadline) for a in pricing.action_items] == [("Priya", "Friday")]
    assert any("redesign" in kw for q in pricing.open_questions for kw in q)
