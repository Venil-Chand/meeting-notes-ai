import pytest
from evaluation.cases import load_cases


def test_deadlines_case():
    cases = {x.name: x for x in load_cases()}
    d = cases["deadlines"]
    deadlines = [a.deadline for a in d.action_items]
    assert "Not specified" in deadlines and len(set(deadlines)) >= 3
    assert d.transcript.lower().count("make it") + d.transcript.lower().count("move it to") >= 1
    missing = [x for x in deadlines if x != "Not specified" and x.lower() not in d.transcript.lower()]
    assert not missing, missing


def test_questions_case():
    cases = {x.name: x for x in load_cases()}
    q = cases["questions"]
    assert q.transcript.count("?") >= 2 and len(q.open_questions) == 1
