import pytest

from meeting_notes.commitments import find_assignments


def test_find_assignments_direct():
    t = "Alex: Priya, please send the invoice.\nAlex: Jordan will draft the plan by Monday.\nAlex: I think it will rain. They will see. We will meet."
    result = find_assignments(t)
    assert len(result) == 2
    assert result[0] == {"task": "Send the invoice", "owner": "Priya", "quote": "Priya, please send the invoice."}
    assert result[1] == {"task": "Draft the plan by Monday", "owner": "Jordan", "quote": "Jordan will draft the plan by Monday."}


def test_find_assignments_excluded_names():
    t = "Alex: I will do it.\nAlex: We will go together.\nAlex: It will work.\nAlex: This will fail.\nAlex: That will pass.\nAlex: There will be a meeting.\nAlex: They will win.\nAlex: He will come.\nAlex: She will leave."
    result = find_assignments(t)
    assert len(result) == 0


def test_find_assignments_empty_transcript():
    t = ""
    result = find_assignments(t)
    assert result == []
