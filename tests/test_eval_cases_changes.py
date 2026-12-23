from evaluation.cases import load_cases


def test_reassignment_transcript_contains_instead():
    cases = {x.name: x for x in load_cases()}
    r = cases["reassignment"]
    assert "instead" in r.transcript.lower() and r.action_items


def test_withdrawn_transcript_contains_never_mind_or_no_need_to():
    cases = {x.name: x for x in load_cases()}
    w = cases["withdrawn"]
    assert "never mind" in w.transcript.lower() or "no need to" in w.transcript.lower()


def test_action_item_owners_valid_and_keywords_in_transcript():
    cases = {x.name: x for x in load_cases()}
    r, w = cases["reassignment"], cases["withdrawn"]
    for c in (r, w):
        assert all(a.owner == "Unassigned" or a.owner in c.transcript for a in c.action_items)
        assert all(kw.lower() in c.transcript.lower() for a in c.action_items for kw in a.task_keywords), c.name
