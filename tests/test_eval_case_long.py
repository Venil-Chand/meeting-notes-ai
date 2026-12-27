def test_t0209_r1():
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
        out += [f"{c.name}: the speaker {n!r} needs a first name such as Mia or Tom" for n in dict.fromkeys(l.split(":")[0].strip() for l in c.transcript.splitlines() if ":" in l) if len(n) < 2]
        return out + [f"{c.name}: the expected open question {q} needs one line with a question mark and all these words" for q in c.open_questions if not said(q, ("?",))]
    import json, pathlib, tempfile
    with tempfile.TemporaryDirectory() as d:
        pathlib.Path(d, "x.json").write_text(json.dumps({"name": "x", "decisions": [], "open_questions": [], "action_items": [], "transcript": {"hello": ["Mia: Hi.", "Tom: Hello."], "end": ["Mia: Bye."]}}), encoding="utf-8")
        assert load_cases(d)[0].transcript == "Mia: Hi.\nTom: Hello.\nMia: Bye.", "EvalCase must join the lines of all topics with line breaks when the transcript is an object"
    cases = {x.name: x for x in load_cases()}
    c = cases["long_meeting"]
    spoken = [l for l in c.transcript.splitlines() if l.strip()]
    raw = json.loads(pathlib.Path("evaluation/cases/long_meeting.json").read_text(encoding="utf-8"))["transcript"]
    topics = "welcome budget date place parking food drinks cake music games children invitations guests decorations transport helpers photos speeches gifts weather cleaning thanks".split()
    missing = [x for x in topics if not isinstance(raw, dict) or len(raw.get(x, [])) < 4]
    assert len(spoken) >= 60 and len({l.split(":", 1)[0] for l in spoken}) >= 4, f"the transcript has {len(spoken)} lines and needs 60 or more; keep its topics and add these with four lines each: {', '.join(missing)}"
    assert len(c.action_items) >= 4, f"action_items needs one object for each of the four topics that start with next, it has {len(c.action_items)}"
    wrong = wrong_answers(c)
    for l in spoken:
        if ("i'll" in l.lower() or "i will" in l.lower()) and not any(l.startswith(a.owner + ":") and all(w.lower() in l.lower() for w in a.task_keywords) for a in c.action_items):
            wrong.append(f"this line promises something but has no object in action_items: {l}")
    assert not wrong, "\n".join(wrong)
