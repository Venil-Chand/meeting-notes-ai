
from meeting_notes.commitments import find_assignments


def test_find_assignments_basic():
    t = ("Alex: Priya, please send the invoice.\nAlex: Jordan will draft the plan by Monday.\nPriya: OK.\nJordan: Fine.\n"
         "Alex: I think it will rain. They will see. Friday will be fine. Everyone will join. Jordan will be late. Priya will not come.")
    assert find_assignments(t) == [
        {"task": "Send the invoice", "owner": "Priya", "quote": "Priya, please send the invoice."},
        {"task": "Draft the plan by Monday", "owner": "Jordan", "quote": "Jordan will draft the plan by Monday."}
    ]


def test_find_assignments_skip_non_speaker():
    t = ("Alex: Friday will be fine.\nAlex: Everyone will join.")
    assert find_assignments(t) == []


def test_find_assignments_skip_forbidden_words():
    t = ("Alex: Jordan will be late.\nAlex: Priya will not come.")
    assert find_assignments(t) == []
