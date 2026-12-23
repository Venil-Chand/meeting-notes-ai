def test_t0209_03():
    from evaluation.cases import load_cases
    cases = {x.name: x for x in load_cases()}
    for name in ("launch", "office"):
        c = cases[name]; low = c.transcript.lower()
        assert c.decisions and any(w in low for w in ("maybe", "what if", "let's not", "decided against")), name
        assert all(kw.lower() in low for d in c.decisions for kw in d), name
        speakers = {line.split(":", 1)[0] for line in c.transcript.splitlines()}
        assert all(a.owner == "Unassigned" or a.owner in speakers for a in c.action_items), (name, speakers)
