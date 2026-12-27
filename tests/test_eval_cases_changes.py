def test_t0209_04():
    import json, pathlib, re
    from evaluation.cases import load_cases
    for name in ("reassignment", "withdrawn"):
        case = json.loads(pathlib.Path(f"evaluation/cases/{name}.json").read_text(encoding="utf-8"))
        missing = [key for key in ("decisions", "action_items", "open_questions") if key not in case]
        assert not missing, f"evaluation/cases/{name}.json holds only a part of the case. Write these keys, too: {missing}"
    def wrong_answers(c):
        """The expected answers that do not fit the transcript of the case."""
        def said(words, marks, start=""):
            return words and any(l.startswith(start) and all(w.lower() in l.lower() for w in words) and any(m in l.lower() for m in marks) for l in c.transcript.splitlines())
        out = [f"{c.name}: the expected task {a.task_keywords} of {a.owner} needs one line of {a.owner} with I'll or I will and all these words" for a in c.action_items if not said(a.task_keywords, ("i'll", "i will"), a.owner + ":")]
        out += [f"{c.name}: the expected decision {d} needs one line with We agreed or We decided and all these words" for d in c.decisions if not said(d, ("agreed", "decided"))]
        small = "we agreed decided i'll i will it what who how when where why which about the a is are do does can should".split()
        for words in [*c.decisions, *c.open_questions, *(a.task_keywords for a in c.action_items)]:
            good = [x for w in words for x in w.split() if x.lower() not in small][:3]
            out += [f"{c.name}: write {good or 'single words that name the thing itself, such as budget,'} instead of {words}"] if words != good or not words else []
        out += [f"{c.name}: the task_keywords {a.task_keywords} repeat the deadline {a.deadline!r}; name the thing instead, the day stands only in deadline"
                for a in c.action_items if {w.lower() for w in a.task_keywords} & set(a.deadline.lower().split())]
        out += [f"{c.name}: the deadline {a.deadline!r} of {a.task_keywords} does not stand in the transcript; copy it from the line, or write Not specified when the line has no time"
                for a in c.action_items if a.deadline != "Not specified" and a.deadline.lower() not in c.transcript.lower()]
        out += [f"{c.name}: this line has to start with a first name and a colon, as in 'Tom: Hello', not with {l[:30]!r}" for l in c.transcript.splitlines() if not re.match(r"[A-Z][\w-]+: \S", l)]
        return out + [f"{c.name}: the expected open question {q} needs one line with a question mark and all these words" for q in c.open_questions if not said(q, ("?",))]
    cases = {x.name: x for x in load_cases()}
    r, w = cases["reassignment"], cases["withdrawn"]
    wrong = wrong_answers(r) + wrong_answers(w)
    if "instead" not in r.transcript.lower(): wrong.append("reassignment: no line contains instead")
    if not r.action_items or not w.action_items: wrong.append("action_items must hold one task in both files")
    for a in r.action_items:
        who = [l.split(":")[0] for l in r.transcript.splitlines() if all(k.lower() in l.lower() for k in a.task_keywords) and ("i'll" in l.lower() or "i will" in l.lower())]
        if len(set(who)) < 2 or who[-1] != a.owner: wrong.append(f"reassignment: two people must say I'll with {a.task_keywords} and the owner is the last of them; these people say it: {who}, the owner is {a.owner}")
    back = [l.split(":")[0] for l in w.transcript.splitlines() if "never mind" in l.lower() or "no need to" in l.lower()]
    if not back: wrong.append("withdrawn: no line contains never mind or no need to")
    wrong += [f"withdrawn: {a.owner} takes the task back, so it must not be expected" for a in w.action_items if a.owner in back]
    assert not wrong, "\n".join(wrong)
