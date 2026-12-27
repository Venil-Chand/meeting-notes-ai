def test_t0209_05():
    import json, pathlib, re
    from evaluation.cases import load_cases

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
    d, q = cases["deadlines"], cases["questions"]
    wrong = wrong_answers(d) + wrong_answers(q)
    found = [a.deadline for a in d.action_items]
    if "Not specified" not in found or len(set(found)) < 3: wrong.append(f"deadlines: three tasks with three different deadlines are needed, one of them Not specified; found {found}")
    if "make it" not in d.transcript.lower() and "move it to" not in d.transcript.lower(): wrong.append("deadlines: no line contains make it or move it to")
    asked = [l for l in q.transcript.splitlines() if "?" in l]
    if len(asked) < 2 or len(q.open_questions) != 1: wrong.append(f"questions: two lines need a question mark and open_questions holds one entry; found {asked} and {q.open_questions}")
    assert not wrong, "\n".join(wrong)
