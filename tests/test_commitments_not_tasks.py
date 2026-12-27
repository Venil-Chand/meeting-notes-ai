from meeting_notes.commitments import find_commitments


def test_find_commitments_ignores_think():
    t = "Sam: I'll think about it."
    assert [(c["owner"], c["task"]) for c in find_commitments(t)] == []


def test_find_commitments_ignores_be_honest():
    t = "Sam: I'll be honest, it is hard."
    assert [(c["owner"], c["task"]) for c in find_commitments(t)] == []


def test_find_commitments_ignores_try():
    t = "Sam: I'll try to join."
    assert [(c["owner"], c["task"]) for c in find_commitments(t)] == []


def test_find_commitments_ignores_see():
    t = "Sam: I'll see."
    assert [(c["owner"], c["task"]) for c in find_commitments(t)] == []
