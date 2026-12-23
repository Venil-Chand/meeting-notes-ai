from evaluation.run_eval import totals


def test_totals_simple():
    results = [
        {"score": {"owner_correct": 1, "false_decisions": 0}},
        {"score": {"owner_correct": 2, "false_decisions": 1}}
    ]
    assert totals(results) == {"owner_correct": 3, "false_decisions": 1}


def test_totals_empty():
    results = []
    assert totals(results) == {}


def test_totals_with_failed_case():
    results = [
        {"score": {"owner_correct": 1}},
        {"score": {}}
    ]
    assert totals(results) == {"owner_correct": 1}
