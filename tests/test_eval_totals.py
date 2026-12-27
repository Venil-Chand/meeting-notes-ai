from evaluation.run_eval import summary_table

keys = ("action_items_expected", "action_items_found", "owner_correct", "deadline_correct", "extra_action_items", "quotes_total", "quotes_verified",
        "decisions_expected", "decisions_found", "false_decisions", "open_questions_expected", "open_questions_found")
first, second = dict(zip(keys, (2, 1, 1, 0, 0, 1, 1, 1, 1, 0, 3, 2))), dict(zip(keys, (4, 4, 3, 2, 1, 4, 3, 2, 1, 0, 1, 1)))
result = lambda name, score: {"name": name, "model": "m", "score": score}
cells = lambda line: [c.strip() for c in line.strip()[1:-1].split("|")]

def test_total_row_appears():
    table = summary_table([result("a", first), result("b", second), result("c", {})]).splitlines()
    assert [cells(line)[0] for line in table[2:]] == ["a", "b", "c", "Total (2 of 3 cases)"], table

def test_total_row_values():
    table = summary_table([result("a", first), result("b", second), result("c", {})]).splitlines()
    assert cells(table[-1]) == ["Total (2 of 3 cases)", "5/6", "4/6", "2/6", "1", "4/5", "2/3", "0", "3/4"], table[-1]

def test_no_total_for_one_case():
    assert "Total" not in summary_table([result("a", first), result("c", {})]), "one case needs no total"
