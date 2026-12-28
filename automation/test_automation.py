"""Tests for the workflow helpers. Run: python -m pytest automation/test_automation.py"""
import ast
import datetime as dt
import http.server
import json
import os
import subprocess
import textwrap
import threading

import pytest

import agent
import ops


def git(repo, *args, env=None):
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, env={**os.environ, **(env or {})})


def make_commit(repo, path, text, msg, when="2027-01-20T14:30:00+13:00", author=ops.AUTHOR, committer=ops.BOT):
    (repo / path).parent.mkdir(parents=True, exist_ok=True)
    (repo / path).write_text(text)
    git(repo, "add", path)
    git(repo, "commit", "-q", "-m", msg, env={
        "GIT_AUTHOR_NAME": author[0], "GIT_AUTHOR_EMAIL": author[1], "GIT_AUTHOR_DATE": when,
        "GIT_COMMITTER_NAME": committer[0], "GIT_COMMITTER_EMAIL": committer[1], "GIT_COMMITTER_DATE": when})


@pytest.fixture
def repo(tmp_path, monkeypatch):
    git(tmp_path, "init", "-q", "-b", "main")
    make_commit(tmp_path, "README.md", "x", "setup", author=("Owner", "o@example.com"), committer=("Owner", "o@example.com"))
    monkeypatch.setattr(ops, "ROOT", tmp_path)
    monkeypatch.setattr(agent, "ROOT", tmp_path)
    monkeypatch.setitem(agent.ENV, "PYTHONPATH", str(tmp_path))
    return tmp_path


def test_window_is_inclusive():
    assert ops.in_window(dt.date(2027, 1, 20)) and ops.in_window(dt.date(2027, 2, 14))
    assert not ops.in_window(dt.date(2027, 1, 19)) and not ops.in_window(dt.date(2027, 2, 15))
    assert not ops.in_window(dt.date(2028, 1, 25))


def test_gate_in_schedule_mode(repo, monkeypatch, tmp_path_factory):
    import argparse, pathlib, shutil
    (repo / "backlog").mkdir()
    for day in ("2027-01-20", "2027-01-21", "2027-02-13", "2027-02-14"):
        shutil.copy(pathlib.Path(__file__).parent.parent / "backlog" / f"{day}.toml", repo / "backlog")
    git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")
    out = tmp_path_factory.mktemp("gh") / "out.txt"
    monkeypatch.setenv("GITHUB_OUTPUT", str(out))
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)

    def gate(day, closed="false"):
        out.write_text("")
        monkeypatch.setattr(ops, "auckland_today", lambda: day)
        ops.cmd_gate(argparse.Namespace(mode="schedule", backlog="", branch="", windows="false", final="false", closed=closed))
        return dict(line.split("=", 1) for line in out.read_text().splitlines())

    assert gate(dt.date(2027, 1, 19)) == {"go": "false"}  # outside the window: stop before anything else
    g = gate(dt.date(2027, 1, 20))
    assert (g["go"], g["backlog"], g["branch"], g["target"], g["base"], g["start"]) == (
        "true", "backlog/2027-01-20.toml", "auto/2027-01-20", "main", "origin/main", "origin/main")
    assert (g["need_model"], g["need_ollama"], g["cap"], g["windows"]) == ("true", "true", "999", "false")
    assert gate(dt.date(2027, 2, 13))["windows"] == "true"
    g = gate(dt.date(2027, 2, 14))
    assert (g["cap"], g["windows"]) == ("7", "true")

    # Midnight passed or a run failed: the previous date's tested work lands first, once per run.
    make_commit(repo, "meeting_notes/a.py", "1", "T1\n\nTask-ID: T0120-01")
    git(repo, "update-ref", "refs/remotes/origin/auto/2027-01-20", "HEAD")
    assert gate(dt.date(2027, 1, 20))["closing"] == "false"  # the date itself just continues
    g = gate(dt.date(2027, 1, 21))
    assert (g["date"], g["branch"], g["start"], g["closing"], g["need_model"], g["need_ollama"], g["on_branch"], g["landed"]) == (
        "2027-01-20", "auto/2027-01-20", "origin/auto/2027-01-20", "true", "false", "true", "1", "0")
    g = gate(dt.date(2027, 1, 21), closed="true")
    assert (g["date"], g["closing"], g["need_model"]) == ("2027-01-21", "false", "true")
    make_commit(repo, "meeting_notes/b.py", "1", "T2\n\nTask-ID: T0120-02")
    git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")  # merged, and main has moved on
    assert gate(dt.date(2027, 1, 21))["date"] == "2027-01-21"
    # The last date ended without its release: 15 February publishes it, and does nothing once it exists.
    g = gate(dt.date(2027, 2, 15))
    assert (g["date"], g["need_model"], g["final"]) == ("2027-02-14", "false", "true")
    assert gate(dt.date(2027, 2, 15), closed="true") == {"go": "false"}
    git(repo, "tag", "v1.0.0")
    assert gate(dt.date(2027, 2, 15)) == {"go": "false"}
    g = gate(dt.date(2027, 2, 14))  # later starts on the last date do not publish it again
    assert (g["final"], g["windows"]) == ("false", "false")


@pytest.mark.parametrize("hour, final", [(0, "false"), (9, "false"), (21, "true")])
def test_the_last_date_is_not_closed_before_its_evening(repo, monkeypatch, tmp_path_factory, hour, final):
    import argparse, pathlib, shutil
    (repo / "backlog").mkdir()
    shutil.copy(pathlib.Path(__file__).parent.parent / "backlog" / "2027-02-14.toml", repo / "backlog")
    git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")
    out = tmp_path_factory.mktemp("gh") / "out.txt"
    monkeypatch.setenv("GITHUB_OUTPUT", str(out))
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)

    class Clock(dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2027, 2, 14, hour, 30, tzinfo=ops.TZ).astimezone(tz)

    monkeypatch.setattr(ops.dt, "datetime", Clock)
    ops.cmd_gate(argparse.Namespace(mode="schedule", backlog="", branch="", windows="false", final="false", closed="false"))
    assert f"final={final}" in out.read_text().splitlines()


def test_seven_is_a_floor_except_on_the_release_date():
    assert ops.day_cap(dt.date(2027, 2, 14)) == ops.TARGET == 7
    assert ops.day_cap(dt.date(2027, 1, 20)) > 21 and ops.day_cap(dt.date(2027, 2, 13)) > 21


def test_qualifying_counts_unique_ids_on_the_auckland_date(repo):
    make_commit(repo, "meeting_notes/a.py", "1", "T1\n\nTask-ID: T0120-01")
    make_commit(repo, "meeting_notes/a.py", "2", "again\n\nTask-ID: T0120-01")  # duplicate ID counts once
    make_commit(repo, "meeting_notes/b.py", "3", "status update")  # no Task-ID
    make_commit(repo, "meeting_notes/c.py", "4", "T2\n\nTask-ID: T0120-02", when="2027-01-20T23:59:00+13:00")
    make_commit(repo, "meeting_notes/d.py", "5", "late\n\nTask-ID: T0120-03", when="2027-01-21T00:01:00+13:00")
    make_commit(repo, "meeting_notes/e.py", "6", "utc\n\nTask-ID: T0120-04", when="2027-01-20T10:00:00+00:00")  # 23:00 NZDT
    rows = ops.qualifying("HEAD", dt.date(2027, 1, 20))
    assert [r["ids"][0] for r in rows] == ["T0120-01", "T0120-02", "T0120-04"]
    assert [r["ids"][0] for r in ops.qualifying("HEAD", dt.date(2027, 1, 21))] == ["T0120-03"]
    assert len(ops.qualifying("HEAD", dt.date(2027, 1, 20), known_ids={"T0120-02"})) == 1


def test_validate_rejects_protected_paths_and_wrong_identity(repo):
    base = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True).stdout.strip()
    make_commit(repo, "meeting_notes/ok.py", "x", "ok\n\nTask-ID: R-01")
    assert ops.validate(base, "HEAD", {"R-01"}) == []
    make_commit(repo, "automation/ops.py", "evil", "bad\n\nTask-ID: R-01")
    make_commit(repo, "tests/t.py", "x", "who\n\nTask-ID: R-01", author=("Someone", "s@example.com"))
    make_commit(repo, "tests/u.py", "x", "no id")
    problems = "\n".join(ops.validate(base, "HEAD", {"R-01"}))
    assert "protected path automation/ops.py" in problems
    assert "unexpected author" in problems
    assert "Task-ID" in problems


def test_parse_files_handles_headers_and_nested_fences():
    text = textwrap.dedent('''\
        Here you go.
        **FILE: `docs/guide.md`**
        ```markdown
        # Guide
        ```bash
        streamlit run app.py
        ```
        ```
        FILE: meeting_notes/x.py
        ```python
        X = 1
        ```
        ''')
    files = agent.parse_files(text)
    assert files["meeting_notes/x.py"] == "X = 1\n"
    assert "streamlit run app.py" in files["docs/guide.md"] and files["docs/guide.md"].startswith("# Guide")


TASK = {"id": "R-99", "title": "Add double", "why": "w", "deliverable": "d", "context": [], "needs": [],
        "files": ["meeting_notes/calc.py", "tests/test_calc.py"], "test": "tests/test_calc.py",
        "check": "from meeting_notes.calc import double\nassert double(2) == 4\n"}
GOOD = ("FILE: meeting_notes/calc.py\n```python\ndef double(x):\n    return 2 * x\n```\n"
        "FILE: tests/test_calc.py\n```python\nfrom meeting_notes.calc import double\n\ndef test_double():\n    assert double(3) == 6\n```\n")
WEAK = GOOD.replace("from meeting_notes.calc import double\n\ndef test_double():\n    assert double(3) == 6",
                    "def test_nothing():\n    assert True")


def test_develop_commits_only_after_red_green(repo, monkeypatch):
    answers = iter([WEAK, GOOD])  # the test of the first cannot detect anything
    monkeypatch.setattr(agent, "chat", lambda model, prompt, attempt=1: (next(answers), {"eval_count": 10}))
    stats = {"model": "fake", "attempts": 0, "model_seconds": 0.0, "eval_seconds": 0.0,
             "prompt_tokens": 0, "output_tokens": 0, "log": []}
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 2, (detail, stats["log"])
    assert "does not detect the missing behaviour" in stats["log"][0]
    assert stats["red_green"].startswith("new test fails on the old code")
    sha = agent.commit(TASK, files, stats, "fake", "local run")
    stamp = dt.datetime.fromisoformat(ops.git("log", "-1", "--format=%aI", sha))
    assert stamp.utcoffset() == dt.datetime.now(ops.TZ).utcoffset()  # GitHub counts it for the Auckland date
    body = subprocess.run(["git", "log", "-1", "--format=%an|%ce|%B", sha], cwd=repo, capture_output=True, text=True).stdout
    assert body.startswith(f"{ops.AUTHOR[0]}|{ops.BOT[1]}|R-99: Add double") and "Task-ID: R-99" in body


def test_develop_says_when_only_the_new_test_is_wrong(repo, monkeypatch):
    wrong_test = GOOD.replace("assert double(3) == 6", "assert double(3) == 7")
    prompts, stats = fake_model(monkeypatch, wrong_test, GOOD.replace("return 2 * x", "return x"))
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 2, (detail, stats["log"])
    assert "return 2 * x" in files["meeting_notes/calc.py"], "code that meets the specification stays while its test is corrected"
    assert "meeting_notes/calc.py (complete file)" in prompts[0] and "meeting_notes/calc.py (complete file)" not in prompts[1]
    assert "Your finished meeting_notes/calc.py" in prompts[1]
    assert "your own new test file tests/test_calc.py fails" in stats["log"][0], stats["log"]
    suggestion = agent.summarize("x\nE   assert 1\nIf unsure, write tests/t.py as exactly:\n```python\ndef test_r_99():\n    pass\n```")
    assert suggestion.endswith("If unsure, write tests/t.py as exactly:\n```python\ndef test_r_99():\n    pass\n```")


def test_develop_keeps_the_check_as_the_test_when_the_models_test_contradicts_it(repo, monkeypatch):
    contradicting = GOOD.replace("assert double(3) == 6", "assert double(3) == 7")
    monkeypatch.setattr(agent, "chat", lambda model, prompt, attempt=1: (contradicting, {"eval_count": 10}))
    stats = {"model": "fake", "attempts": 0, "model_seconds": 0.0, "eval_seconds": 0.0,
             "prompt_tokens": 0, "output_tokens": 0, "log": []}
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 2 and stats["test_from_check"], (detail, stats["log"])
    assert files["tests/test_calc.py"].startswith("def test_r_99():\n    from meeting_notes.calc import double")
    sha = agent.commit(TASK, files, stats, "fake", "local run")
    body = subprocess.run(["git", "log", "-1", "--format=%B", sha], cwd=repo, capture_output=True, text=True).stdout
    assert "acceptance check is kept as its regression test" in body and "kept as the test, fails on the old code" in body


def test_develop_keeps_the_check_as_the_test_when_the_models_test_proves_nothing(repo, monkeypatch):
    _, stats = fake_model(monkeypatch, WEAK, WEAK)
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 2 and stats["test_from_check"], (detail, stats["log"])
    assert files["tests/test_calc.py"].startswith("def test_r_99():") and stats["red_green"].startswith("the acceptance check, kept as the test")


def test_develop_reads_a_new_file_that_comes_as_a_changed_place(repo, monkeypatch):
    marked = GOOD.replace("```python\n", "```python\n<<<<<<< SEARCH\n=======\n").replace("\n```\n", "\n>>>>>>> REPLACE\n```\n")
    _, stats = fake_model(monkeypatch, marked)
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 1, (detail, stats["log"])
    assert files["meeting_notes/calc.py"] == "def double(x):\n    return 2 * x\n" and "SEARCH" not in files["tests/test_calc.py"]


def test_develop_keeps_the_check_as_the_test_when_the_models_test_is_never_valid_python(repo, monkeypatch):
    broken = GOOD.replace("assert double(3) == 6", "assert double(3}) == 6")
    _, stats = fake_model(monkeypatch, broken, broken)
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 2 and stats["test_from_check"], (detail, stats["log"])
    assert "tests/test_calc.py is not valid Python" in stats["log"][0] and files["tests/test_calc.py"].startswith("def test_r_99():")
    agent.write_all({"meeting_notes/calc.py": None, "tests/test_calc.py": None})
    _, stats = fake_model(monkeypatch, broken, broken)  # the test itself is the work: nothing may take its place
    assert agent.develop({**TASK, "files": ["tests/test_calc.py"]}, "fake", stats)[0] == "blocked", stats["log"]


def test_develop_asks_only_for_the_test_when_the_code_is_right(repo, monkeypatch):
    code, test = GOOD.split("FILE: tests")[0], "FILE: tests" + GOOD.split("FILE: tests")[1]
    for first, said in ((code, "You must write the test file"), (GOOD.replace("double(3) == 6", "double(3}) == 6"), "is not valid Python")):
        prompts, stats = fake_model(monkeypatch, first, test)
        status, detail, files = agent.develop(TASK, "fake", stats)
        assert status == "done" and stats["attempts"] == 2 and not stats["test_from_check"], (detail, stats["log"])
        assert said in stats["log"][0] and said in prompts[1] and "Your finished meeting_notes/calc.py" in prompts[1]
        assert prompts[1].endswith("Files you may write: tests/test_calc.py (complete file)")
        assert "return 2 * x" in files["meeting_notes/calc.py"] and "double(3) == 6" in files["tests/test_calc.py"]
        agent.write_all({"meeting_notes/calc.py": None, "tests/test_calc.py": None})
    prompts, stats = fake_model(monkeypatch, code.replace("2 * x", "3 * x"), GOOD)  # wrong code is written again, too
    assert agent.develop(TASK, "fake", stats)[0] == "done" and "meeting_notes/calc.py (complete file)" in prompts[1]


def test_develop_never_loses_finished_code_to_a_wrong_test(repo, monkeypatch):
    contradicting, code_only = GOOD.replace("assert double(3) == 6", "assert double(3) == 7"), GOOD.split("FILE: tests")[0]
    _, stats = fake_model(monkeypatch, contradicting, code_only)  # the retry repeats the code and leaves out the test
    status, detail, _ = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 2 and stats["test_from_check"], (detail, stats["log"])
    agent.write_all({"meeting_notes/calc.py": None, "tests/test_calc.py": None})
    wrong = [GOOD.replace("return 2 * x", f"return {n} * x") for n in (3, 4, 5)]
    _, stats = fake_model(monkeypatch, *wrong, contradicting)  # right for the first time in the last attempt
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 4 and stats["test_from_check"], (detail, stats["log"])
    assert "return 2 * x" in files["meeting_notes/calc.py"]


def test_merge_moves_a_block_with_its_first_line():
    old = "source = pick()\nif source:\n    name = box()\n\n    if name:\n        show(name)\nend()\n"
    edit = "<<<<<<< SEARCH\n{}\n=======\n{}\n>>>>>>> REPLACE\n".format
    inside = "with fold():\n    source = pick()\n    if source:\n        name = box()\n\n        if name:\n            show(name)\nend()\n"
    assert agent.merge("app.py", old, edit("source = pick()\nif source:", "with fold():\n    source = pick()\n    if source:")) == (inside, "")
    assert agent.merge("app.py", inside, edit("with fold():\n    source = pick()\n    if source:", "source = pick()\nif source:")) == (old, "")
    whole = edit(old[:-7], inside[:-7])  # the block is in the answer already: nothing moves twice
    assert agent.merge("app.py", old, whole) == (inside, "")
    header = edit("source = pick()\nif source:", "with fold():\n    source = pick()\n    if source:")
    body = edit("    name = box()\n\n    if name:\n        show(name)", "        name = box()\n\n        if name:\n            show(name)")
    assert agent.merge("app.py", old, header + "\n" + body) == (inside, "")
    assert agent.merge("app.py", old, edit("if source:", "if source and ready:"))[0] == old.replace("if source:", "if source and ready:")


def test_merge_drops_a_copied_header_without_its_body():
    """A small model ends its change with the header of another function, as in the example of the answer format."""
    edit = lambda find, put: f"<<<<<<< SEARCH\n{find}\n=======\n{put}\n>>>>>>> REPLACE\n"  # noqa: E731
    old = "def a(x):\n    return x\n\n\n@cache\ndef b():\n    return 1\n\n\ndef c():\n    return 2\n"
    for copied in ("@cache\ndef b():", "def b():", "def c():"):
        assert agent.merge("m.py", old, edit("    return x", f"    return x + 1\n\n\n{copied}")) == (old.replace("return x", "return x + 1"), "")
    assert agent.merge("m.py", old, edit("def a(x):", "def a(x, y):")) == (old.replace("a(x)", "a(x, y)"), "")
    assert agent.merge("m.py", "def f():\n    return 1\n", edit("def f():", "class A:\n    def f():")) == ("class A:\n    def f():\n        return 1\n", "")
    assert agent.merge("m.py", old, edit("def c():", "def d():\n    return 0\n\n\ndef c():")) == (old.replace("def c", "def d():\n    return 0\n\n\ndef c"), "")


def test_merge_never_loses_or_halves_a_function():
    edit = lambda find, put: f"<<<<<<< SEARCH\n{find}\n=======\n{put}\n>>>>>>> REPLACE\n"  # noqa: E731
    old = "def a(x: int):\n    y = x\n    return y\n\n\ndef b(y):\n    return y\n"
    new = "def c():\n    \"\"\"Doc.\n\n    More.\"\"\"\n    return 3"
    for text in (f"    return y\n\n\n{new}", f"{new}\n\n\n    return y"):  # the line stands there twice, but a new function fits anywhere
        assert agent.merge("m.py", old, edit("    return y", text)) == (f"{old}\n\n{new}\n", "")
    main = '\n\nif __name__ == "__main__":\n    b(1)\n'
    text, note = agent.merge("m.py", old + main, edit("    return y", f"    return y\n\n\n{new}"))
    assert text.endswith(f"{new}\n{main}") and not note
    for path, put in (("app.py", f"    return y\n\n\n{new}"), ("m.py", "    return y + 1"), ("m.py", "    return y\n\n\ndef c(:")):
        text, note = agent.merge(path, old, edit("    return y", put))
        assert text == old and "not in" in note
    # The model replaces an empty function that only it knows. One that stands in the file is never replaced by guess.
    assert agent.merge("m.py", old, edit("def c():\n    return None", new)) == (f"{old}\n\n{new}\n", "")
    text, note = agent.merge("m.py", old, edit("def b(z):\n    pass", "def b(z):\n    return z"))
    assert text == old and "not in" in note
    # The function above comes again with another first line: its old body must not go without its old first line.
    again = "def a(x):\n    y = x\n    return y"
    assert agent.merge("m.py", old, edit("def b(y):", f"{again}\n\n\ndef b(y):")) == (old.replace("x: int", "x"), "")


def test_merge_finds_a_place_with_one_line_copied_wrong():
    """A small model writes a comment from memory. The lines around it show the place, and the file keeps its own comment."""
    edit = lambda find, put: f"<<<<<<< SEARCH\n{find}\n=======\n{put}\n>>>>>>> REPLACE\n"  # noqa: E731
    old = 'def a(x):\n    """Doc.\n\n    x: the text (not used yet)\n    """\n    y = x\n    return y\n\n\ndef b(x):\n    y = x\n    return y\n'
    find = 'def a(x):\n    """Doc.\n\n    x: the text\n    """\n    y = x'
    assert agent.merge("m.py", old, edit(find, find + " + 1")) == (old.replace("y = x\n", "y = x + 1\n", 1), "")
    for wrong in (find.replace("Doc.", "Text."), "    y = 0\n    return y"):  # two lines of five, or a short place: too unsure
        text, note = agent.merge("m.py", old, edit(wrong, wrong + " + 1"))
        assert text == old and "not in m.py exactly once" in note


def test_splice_keeps_the_rest_of_the_file():
    old = ('"""Doc."""\nimport re\n\nLIMIT = 1\n\n\ndef a(x):\n    return x\n\n\n@cache\ndef b():\n    return 1\n\n\n'
           'if __name__ == "__main__":\n    a(1)\n')
    new = "import json\nimport re\n\nLIMIT = 2\n\n\n@cache\ndef b():\n    return 2\n\n\ndef c():\n    return json\n"
    assert agent.splice(old, new) == (
        '"""Doc."""\nimport re\nimport json\n\nLIMIT = 2\n\n\ndef a(x):\n    return x\n\n\n@cache\ndef b():\n    return 2\n\n\n'
        'def c():\n    return json\n\n\nif __name__ == "__main__":\n    a(1)\n')
    assert agent.splice("def a():\n    return 1\n", "def b():\n    return 2\n") == "def a():\n    return 1\n\n\ndef b():\n    return 2\n"
    assert agent.splice(old, old) == old and agent.splice(old, "def b(:\n") == "def b(:\n"


def test_merge_makes_the_change_of_a_miscopied_line_in_the_real_line():
    edit = "<<<<<<< SEARCH\n{}\n=======\n{}\n>>>>>>> REPLACE"
    old = "if name:\n    text = st.text_area('Meeting transcript')\n    st.text_area('Transcript', SAMPLES[name], disabled=True)\n"
    wrong = "        text = st.text_area('Transcript', SAMPLES[name], disabled=True)"
    new, note = agent.merge("app.py", old, edit.format(wrong, wrong.replace("True)", "True, help='A sample.')")))
    assert (new, note) == (old.replace("True)", "True, help='A sample.')"), "")
    twice = "first = area('Transcript', 1)\nsecond = area('Transcript', 1)\n"  # which of the two is meant?
    new, note = agent.merge("app.py", twice, edit.format("text = area('Transcript', 1)", "text = area('Transcript', 2)"))
    assert new == twice and "not in app.py exactly once" in note
    same = "size = area('Transcript', height=100)\n"  # the slip and the change concern the same word
    new, note = agent.merge("app.py", same, edit.format("size = area('Transcript', height=200)", "size = area('Transcript', height=300)"))
    assert new == same and "The nearest lines in the file are:\nsize = area('Transcript', height=100)" in note


def test_merge_puts_the_changed_places_of_a_script_in():
    old = "client = a()\nif st.button('Go'):\n    run()\nst.divider()\nst.divider()\n"
    place = "<<<<<<< SEARCH\n{}\n=======\n{}\n>>>>>>> REPLACE\n"
    go = place.format("if st.button('Go'):  ", "ready = 1\nif st.button('Go', disabled=not ready):")
    assert agent.merge("app.py", old, go) == (old.replace("if st.button('Go'):", "ready = 1\nif st.button('Go', disabled=not ready):"), "")
    # a text that is missing or occurs twice is reported and changes nothing
    text, note = agent.merge("app.py", old, place.format("st.title('x')", "") + place.format("st.divider()", ""))
    assert text == old and note.endswith("st.title('x')\n---\nst.divider()")
    assert agent.merge("app.py", old, "whole = 1\n") == ("whole = 1\n", "")  # a script that came whole
    indented = place.format("client = a()", "if go:\n    client = a()")  # an exact copy may get another indentation on purpose
    assert agent.merge("app.py", old, indented)[0] == old.replace("client = a()", "if go:\n    client = a()")
    # wrong indentation of the copied lines, as small models write it: known lines keep their own, new lines follow
    old = "if a:\n    try:\n        go()\n    except E as e:\n        st.error(str(e))  \n"
    assert agent.merge("app.py", old, place.format("st.error(str(e))", "st.error(friendly(e))\nif b:\n    log(e)"))[0] == (
        old.replace("        st.error(str(e))  \n", "        st.error(friendly(e))\n        if b:\n            log(e)\n"))
    assert agent.merge("app.py", old, place.format("    st.error(str(e))", "    st.error(str(e))\n\nif not a:\n    stop()"))[0] == (
        old + "\nif not a:\n    stop()\n")
    module = "def a():\n    return 1\n"
    assert agent.merge("meeting_notes/a.py", module, "def a():\n    return 2\n") == ("def a():\n    return 2\n", "")
    text, note = agent.merge("meeting_notes/a.py", module, "    x = 1\n    return x\n")  # a piece of a function is not used
    assert text == module and "Send every changed function whole" in note


def test_parse_files_joins_the_changed_parts_of_one_file():
    block = "FILE: app.py\n```python\n{}\n```\n"
    places = [f"<<<<<<< SEARCH\n{x} = 1\n=======\n{x} = 2\n>>>>>>> REPLACE" for x in "ab"]
    text = "".join(block.format(b) for b in places)[:-len("```\n")]  # the last fence may be missing
    assert agent.merge("app.py", "a = 1\nb = 1\n", agent.parse_files(text, {"app.py"})["app.py"]) == ("a = 2\nb = 2\n", "")
    assert agent.parse_files("FILE: app.py\n```python\na = 1\n") == {}  # a whole file without its end is not used
    assert agent.parse_files(block.format("a = 1") + block.format("a = 2"), {"app.py"}) == {"app.py": "a = 2\n"}  # whole file twice
    twice = block.replace("app.py", "meeting_notes/x.py")
    new = agent.parse_files(twice.format("def a():\n    return 2") + twice.format("def a():\n    return 3"), {"meeting_notes/x.py"})
    assert agent.splice("def a():\n    return 1\n", new["meeting_notes/x.py"]) == "def a():\n    return 3\n"


def fake_model(monkeypatch, *answers):
    prompts, left = [], iter(answers)
    monkeypatch.setattr(agent, "chat", lambda model, prompt, attempt=1: (prompts.append(prompt), (next(left), {}))[1])
    return prompts, {"model": "fake", "attempts": 0, "model_seconds": 0.0, "eval_seconds": 0.0, "prompt_tokens": 0, "output_tokens": 0, "log": []}


def test_summarize_says_when_a_line_only_comes_too_late(repo):
    (repo / "app.py").write_text("if go:\n    use(replace)\nreplace = checkbox()\n", encoding="utf-8")
    problem = "x\nE   NameError: name 'replace' is not defined\nE   NameError: name 'other' is not defined"
    first, second = agent.summarize(problem).splitlines()[-2:]
    assert first.endswith("Move this line up, above the place that uses it: replace = checkbox()")
    assert "`other` is used but never defined" in second


def test_summarize_names_the_fields_of_an_object(repo):
    (repo / "meeting_notes").mkdir(exist_ok=True)
    (repo / "meeting_notes/models.py").write_text("class Item(Base):\n    task: str\n    owner: str = ''\n\n    def key(self):\n"
                                                  "        x: int = 1\n\n\nclass Other(Base):\n    text: str\n", encoding="utf-8")
    text = agent.summarize("The acceptance check failed:\nE   AttributeError: 'Item' object has no attribute 'text'")
    assert "Item has no 'text'. It is an object with the fields task, owner; read them with a dot, as in x.task." in text
    assert "Hint" not in agent.summarize("The acceptance check failed:\nE   AttributeError: 'list' object has no attribute 'text'")


def test_slips_names_lost_and_doubled_lines_with_their_place():
    old = "# note\nimport os\nconfig = load()\n\nif button('Example'):\n    show(config)\nreplace = checkbox()\n\nif button('Go'):\n    go()\n"
    new = "import os\nconfig = load()\n\nready = True\nif button('Go', ready):\n    go()\n"
    assert agent.slips("app.py", old, new).endswith("at the same place:\n(after the line `config = load()`)\n"
                                                    "if button('Example'):\n    show(config)\nreplace = checkbox()")
    assert agent.slips("app.py", old, old + "extra = 1\n") == ""
    assert agent.slips("app.py", "def a() -> None:\n    render()\n", "def a() -> str:\n    x = render()\n    return x\n") == ""  # changed, not lost
    block = "".join(f"value_number_{i} = compute({i})\n" for i in range(5))
    assert "contains a block twice" in agent.slips("app.py", block, block + block)
    assert agent.slips("app.py", block, block + "value_number_1 = compute(1)\n") == ""


def test_develop_puts_checks_without_a_test_function_into_one(repo, monkeypatch):
    prompts, stats = fake_model(monkeypatch, GOOD.replace("def test_double():\n    assert", "assert"))
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 1, (detail, stats["log"])
    assert files["tests/test_calc.py"].startswith("def test_") and "\n    assert double(3) == 6" in files["tests/test_calc.py"]


def test_develop_keeps_the_last_version_of_a_test_that_is_repeated_with_a_slip(repo, monkeypatch):
    wrong = GOOD.replace("return 2 * x", "return 3 * x")
    prompts, stats = fake_model(monkeypatch, wrong, GOOD.replace("assert double(3) == 6", "assert all(n for n) and double(3) == 6"))
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 2, stats["log"]
    assert "return 2 * x" in files["meeting_notes/calc.py"] and "all(" not in files["tests/test_calc.py"]


def test_develop_keeps_files_a_retry_does_not_send_again_and_says_which_lines_were_lost(repo, monkeypatch):
    make_commit(repo, "meeting_notes/calc.py", "LIMIT_FOR_ALL = 10\n\n\ndef double(x):\n    return x\n", "old", author=("O", "o@x"), committer=("O", "o@x"))
    wrong = GOOD.replace("return 2 * x", "return 3 * x")
    whole = GOOD.split("FILE: tests/")[0].replace("def double", "LIMIT_FOR_ALL = 10\n\n\ndef double")
    prompts, stats = fake_model(monkeypatch, wrong, whole)  # the second answer has no test file
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 2, stats["log"]
    assert "(at the top)\nLIMIT_FOR_ALL = 10" in prompts[1] and "A file you do not send again stays" in prompts[1]
    assert "LIMIT_FOR_ALL" in files["meeting_notes/calc.py"] and "assert double(3) == 6" in files["tests/test_calc.py"]


def test_develop_puts_changed_places_of_any_file_into_its_last_version(repo, monkeypatch):
    wrong_test = GOOD.replace("assert double(3) == 6", "assert double(3) == 7")
    patch = ("FILE: tests/test_calc.py\n```python\n<<<<<<< SEARCH\n    assert double(3) == 7\n=======\n"
             "    assert double(3) == 6\n>>>>>>> REPLACE\n```\n")
    _, stats = fake_model(monkeypatch, wrong_test, patch)  # a whole test file was asked for, the model sent one place
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 2, stats["log"]
    assert "assert double(3) == 6" in files["tests/test_calc.py"] and "SEARCH" not in files["tests/test_calc.py"]


def test_develop_replaces_a_wrong_own_test_even_while_an_older_test_fails_too(repo, monkeypatch):
    make_commit(repo, "meeting_notes/calc.py", "def double(x):\n    return x\n", "old", author=("O", "o@x"), committer=("O", "o@x"))
    make_commit(repo, "tests/test_calc_old.py", "from meeting_notes.calc import double\n\ndef test_old():\n    assert double(1) == 1\n",
                "old test", author=("O", "o@x"), committer=("O", "o@x"))
    contradicting = GOOD.replace("assert double(3) == 6", "assert double(3) == 7")
    updated = "FILE: tests/test_calc_old.py\n```python\nfrom meeting_notes.calc import double\n\ndef test_old():\n    assert double(1) == 2\n```\n"
    prompts, stats = fake_model(monkeypatch, contradicting, contradicting, updated)
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 3 and stats["test_from_check"], (detail, stats["log"])
    assert "double(3) == 7" not in prompts[2].split("## Your previous attempt failed")[1]  # only the older test is left to fix
    assert files["tests/test_calc.py"].startswith("def test_r_99():") and stats["updated_tests"] == ["tests/test_calc_old.py"]


LIMIT = GOOD.replace("def double", "LIMIT = 10\n\n\ndef double", 1)  # keeps the older LIMIT, which GOOD loses


def test_develop_reruns_the_checks_of_finished_tasks_that_share_a_changed_file(repo, monkeypatch):
    make_commit(repo, "meeting_notes/calc.py", "LIMIT = 10\n\n\ndef double(x):\n    return x\n", "old", author=("O", "o@x"), committer=("O", "o@x"))
    for i, path, check in (("R-94", "meeting_notes/calc.py", "from meeting_notes.calc import LIMIT\nassert LIMIT == 10\n"),
                           ("R-95", "meeting_notes/calc.py", "assert False, 'failed long ago'\n"), ("R-96", "app.py", "assert False\n")):
        monkeypatch.setitem(agent.TASKS, i, {"id": i, "title": f"Older {i}", "behaviour": "Keep it.", "files": [path], "check": check})
    monkeypatch.setattr(agent, "FINISHED", {"R-94", "R-95", "R-96"})
    prompts, stats = fake_model(monkeypatch, GOOD, LIMIT)  # no test notices the lost LIMIT, only the check of R-94 does
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 2, (detail, stats["log"])
    assert "breaks the original requirement of task R-94 (Older R-94): Keep it." in prompts[1]
    assert stats["rechecked"] == 1  # R-95 failed before this change, so it is not blamed; R-96 shares no file
    sha = agent.commit(TASK, files, stats, "fake", "local run")
    msg = subprocess.run(["git", "log", "-1", "--format=%B", sha], cwd=repo, capture_output=True, text=True).stdout
    assert "Checks of earlier tasks that share these files: 1 still pass." in msg


def test_develop_asks_for_lost_lines_only_while_the_code_is_wrong(repo, monkeypatch):
    make_commit(repo, "meeting_notes/calc.py", "UNUSED_LIMIT = 10\n\n\ndef double(x):\n    return x\n", "old", author=("O", "o@x"), committer=("O", "o@x"))
    wrong_code, wrong_test = GOOD.replace("return 2 * x", "return 3 * x"), GOOD.replace("== 6", "== 7")
    prompts, stats = fake_model(monkeypatch, wrong_code, wrong_test, GOOD)
    assert agent.develop(TASK, "fake", stats)[0] == "done" and stats["attempts"] == 3, stats["log"]
    assert "no longer has" in prompts[1] and "UNUSED_LIMIT = 10" in prompts[1]
    assert "Keep the implementation" in prompts[2] and "no longer has" not in prompts[2]


def test_develop_puts_back_a_function_that_another_file_imports(repo, monkeypatch):
    old = "LIMIT = 10\n\n\ndef limit(x):\n    return min(x, LIMIT)\n\n\ndef unused():\n    return 0\n"
    make_commit(repo, "meeting_notes/calc.py", old, "old", author=("O", "o@x"), committer=("O", "o@x"))
    make_commit(repo, "app.py", "from meeting_notes.calc import (\n    limit,\n    LIMIT,\n)\nlimit(LIMIT)\n", "page", author=("O", "o@x"), committer=("O", "o@x"))
    places = GOOD.replace("def double(x):\n    return 2 * x\n", f"<<<<<<< SEARCH\n{old}=======\ndef double(x):\n    return 2 * x\n>>>>>>> REPLACE\n", 1)
    _, stats = fake_model(monkeypatch, places)
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 1, (detail, stats["log"])
    code = files["meeting_notes/calc.py"]
    assert "LIMIT = 10" in code and "def limit(x):\n    return min(x, LIMIT)\n" in code and "def double" in code and "unused" not in code


def test_develop_goes_back_to_the_original_when_a_repeated_file_lost_what_another_feature_needs(repo, monkeypatch):
    old = "def limit(x):\n    if x > 10:\n        return 10\n    return x\n\n\ndef double(x):\n    return x\n"
    limits = "from meeting_notes.calc import limit\nassert limit(11) == 10\n"
    make_commit(repo, "meeting_notes/calc.py", old, "old", author=("O", "o@x"), committer=("O", "o@x"))
    make_commit(repo, "tests/test_limit.py", "def test_limit():\n    from meeting_notes.calc import limit\n    assert limit(11) == 10\n", "old test",
                author=("O", "o@x"), committer=("O", "o@x"))
    monkeypatch.setitem(agent.TEST_OWNERS, "tests/test_limit.py", {"id": "R-95", "title": "Limit", "behaviour": "Stops at 10.", "check": limits})
    lossy = GOOD.replace("def double", "def limit(x):\n    return x\n\n\ndef double", 1)
    places = ("FILE: meeting_notes/calc.py\n```python\n<<<<<<< SEARCH\ndef double(x):\n    return x\n=======\n"
              "def double(x):\n    return 2 * x\n>>>>>>> REPLACE\n```\n")
    prompts, stats = fake_model(monkeypatch, lossy, places)
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 2, (detail, stats["log"])
    assert files["meeting_notes/calc.py"] == old.replace("double(x):\n    return x", "double(x):\n    return 2 * x")
    assert f"File you may write: meeting_notes/calc.py\n```\n{old}" in prompts[1] and "no longer has" not in prompts[1]
    assert "meeting_notes/calc.py (only its changed places)" in prompts[1] and "stands the original again" in prompts[1]


def test_develop_goes_back_to_the_original_when_a_repeated_file_changed_a_function_the_task_does_not_name(repo, monkeypatch):
    old = "def hello(name):\n    return f'Good morning, dear {name}.'\n\n\ndef double(x):\n    return x\n"
    hello = "from meeting_notes.calc import hello\nassert hello('Mia') == 'Good morning, dear Mia.'\n"
    make_commit(repo, "meeting_notes/calc.py", old, "old", author=("O", "o@x"), committer=("O", "o@x"))
    old_test = agent.as_test({"id": "R-95"}, hello)
    make_commit(repo, "tests/test_hello.py", old_test + "\n\ndef test_two():\n    assert True\n", "old test", author=("O", "o@x"), committer=("O", "o@x"))
    monkeypatch.setitem(agent.TEST_OWNERS, "tests/test_hello.py", {"id": "R-95", "title": "Hello", "behaviour": "Greets.", "check": hello})
    slip = GOOD.replace("def double", old[:old.index("def double")].replace("{name}.", "{name}") + "def double", 1)
    places = ("FILE: meeting_notes/calc.py\n```python\n<<<<<<< SEARCH\ndef double(x):\n    return x\n=======\n"
              "def double(x):\n    return 2 * x\n>>>>>>> REPLACE\n```\n")
    prompts, stats = fake_model(monkeypatch, slip, places + f"FILE: tests/test_hello.py\n```python\n{old_test}```\n")  # test_two is gone
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 2, (detail, stats["log"])
    assert files["meeting_notes/calc.py"] == old.replace("return x\n", "return 2 * x\n")
    assert f"File you may write: meeting_notes/calc.py\n```\n{old}" in prompts[1] and "stands the original again" in prompts[1]
    assert "tests/test_hello.py" not in files and stats["updated_tests"] == []  # the original test decided


def test_develop_does_not_treat_an_unchanged_old_test_as_an_edit(repo, monkeypatch):
    old_test = "from meeting_notes.calc import LIMIT\n\ndef test_limit():\n    assert LIMIT == 10\n"
    make_commit(repo, "meeting_notes/calc.py", "LIMIT = 10\n\n\ndef double(x):\n    return x\n", "old", author=("O", "o@x"), committer=("O", "o@x"))
    make_commit(repo, "tests/test_limit.py", old_test, "old test", author=("O", "o@x"), committer=("O", "o@x"))
    monkeypatch.setitem(agent.TEST_OWNERS, "tests/test_limit.py", {"id": "R-95", "title": "Limit", "check": "assert False, 'failed long ago'\n"})
    same = f"FILE: tests/test_limit.py\n```python\n{old_test}```\n"
    wrong = LIMIT.replace("LIMIT = 10", "LIMIT = 11")
    prompts, stats = fake_model(monkeypatch, wrong, wrong.replace("return 2 * x", "return 3 * x") + same, LIMIT + same)
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 3 and stats["updated_tests"] == [], (detail, stats["log"])
    assert "you may now write them" in prompts[1] and "without any change" not in prompts[2]


def test_a_failed_check_shows_the_whole_values(repo):
    rc, out = agent.acceptance({"check": "got = ['Draft the agenda and book the room']\nassert got == ['Draft the agenda', 'Book the room']"})
    first = next(line for line in out.splitlines() if line.startswith("E "))
    assert rc and "['Draft the agenda and book the room'] == ['Draft the agenda', 'Book the room']" in first, first


def test_develop_does_not_blame_an_unchanged_file_when_the_check_passed(repo, monkeypatch):
    units = "UNIT = 'cm'\n"
    make_commit(repo, "meeting_notes/units.py", units, "old", author=("O", "o@x"), committer=("O", "o@x"))
    make_commit(repo, "meeting_notes/calc.py", "LIMIT = 10\n\n\ndef double(x):\n    return x\n", "old", author=("O", "o@x"), committer=("O", "o@x"))
    make_commit(repo, "tests/test_limit.py", "from meeting_notes.calc import LIMIT\n\ndef test_limit():\n    assert LIMIT == 10\n",
                "old test", author=("O", "o@x"), committer=("O", "o@x"))
    same = f"FILE: meeting_notes/units.py\n```python\n{units}```\n"
    task = {**TASK, "files": [*TASK["files"], "meeting_notes/units.py"]}
    prompts, stats = fake_model(monkeypatch, LIMIT.replace("LIMIT = 10", "LIMIT = 11") + same, LIMIT)
    status, detail, files = agent.develop(task, "fake", stats)
    assert status == "done" and stats["attempts"] == 2 and "full test suite failed" in stats["log"][0], (detail, stats["log"])
    assert "without any change" not in prompts[1]


def test_develop_offers_no_old_test_when_the_new_code_uses_an_unknown_name(repo, monkeypatch):
    make_commit(repo, "meeting_notes/calc.py", "def double(x):\n    return x\n", "old", author=("O", "o@x"), committer=("O", "o@x"))
    make_commit(repo, "tests/test_zero.py", "from meeting_notes.calc import double\n\ndef test_zero():\n    assert double(0) == 0\n",
                "old test", author=("O", "o@x"), committer=("O", "o@x"))
    prompts, stats = fake_model(monkeypatch, GOOD.replace("return 2 * x", "return 2 * x if x else missing"), GOOD)
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 2, (detail, stats["log"])
    assert "name 'missing' is not defined" in prompts[1] and "tests/test_zero.py" not in prompts[1].split("Files you may write:")[1]


def test_develop_asks_for_the_changed_functions_after_an_unchanged_copy(repo, monkeypatch):
    old = "def half(x):\n    return x / 2\n\n\ndef double(x):\n    return x\n"
    make_commit(repo, "meeting_notes/calc.py", old, "old", author=("O", "o@x"), committer=("O", "o@x"))
    prompts, answers = [], iter([GOOD.replace("def double(x):\n    return 2 * x\n", old), GOOD])
    monkeypatch.setattr(agent, "chat", lambda model, prompt, attempt=1: (prompts.append(prompt), (next(answers), {}))[1])
    stats = {"model": "fake", "attempts": 0, "model_seconds": 0.0, "eval_seconds": 0.0, "prompt_tokens": 0, "output_tokens": 0, "log": []}
    assert agent.develop(TASK, "fake", stats)[0] == "done" and stats["attempts"] == 2, stats["log"]
    assert "You returned meeting_notes/calc.py without any change" in prompts[1] and "without any change" not in prompts[0]
    assert "meeting_notes/calc.py (complete file)" in prompts[0]
    assert "How to answer for meeting_notes/calc.py: it is a long file" in prompts[1]
    assert (repo / "meeting_notes/calc.py").read_text() == old.replace("return x\n", "return 2 * x\n")  # half() is kept


def test_develop_asks_only_for_the_changed_parts_of_a_long_file(repo, monkeypatch):
    rest = "".join(f"VALUE_{i} = {i}\n" for i in range(100))
    make_commit(repo, "meeting_notes/calc.py", rest + "\n\ndef double(x):\n    return x\n", "old", author=("O", "o@x"), committer=("O", "o@x"))
    prompts, stats = fake_model(monkeypatch, GOOD)
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 1, (detail, stats["log"])
    assert "How to answer for meeting_notes/calc.py: it is a long file" in prompts[0] and "tests/test_calc.py (complete file)" in prompts[0]
    assert files["meeting_notes/calc.py"] == rest + "\n\ndef double(x):\n    return 2 * x\n"


def test_the_page_is_changed_in_places_much_earlier_than_a_module():
    asked = lambda path, lines: agent.in_parts(path, "x = 1\n" * lines)  # noqa: E731
    assert [asked("app.py", n) for n in (29, 30)] == [asked("meeting_notes/a.py", n) for n in (99, 100)] == [False, True]
    assert not asked("tests/test_a.py", 300) and not agent.in_parts("app.py", None)


def test_develop_does_not_ask_for_lines_the_model_replaced_on_purpose(repo, monkeypatch):
    rest = "".join(f"VALUE_{i} = {i}\n" for i in range(100))
    make_commit(repo, "meeting_notes/calc.py", rest + "\n\ndef double(x):\n    return x\n", "old", author=("O", "o@x"), committer=("O", "o@x"))
    place = ("FILE: meeting_notes/calc.py\n```python\n<<<<<<< SEARCH\nVALUE_99 = 99\n\n\ndef double(x):\n    return x\n=======\n"
             "def double(x):\n    return 3 * x\n>>>>>>> REPLACE\n```\n")
    test = GOOD[GOOD.index("FILE: tests"):]
    prompts, stats = fake_model(monkeypatch, place + test.replace("double(3) == 6", "double(3"), test, GOOD)
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 3 and "VALUE_99" not in files["meeting_notes/calc.py"], (detail, stats["log"])
    assert "is not valid Python" in prompts[1] and "The acceptance check failed" in prompts[2]
    assert "no longer has" not in prompts[1] + prompts[2]


def test_develop_names_the_places_it_could_not_find_in_a_script(repo, monkeypatch):
    make_commit(repo, "app.py", "value = 1\n" * 100 + "last = 1\n", "old", author=("O", "o@x"), committer=("O", "o@x"))
    task = {**TASK, "files": ["app.py", "tests/test_calc.py"], "check": "assert 'last = 2' in open('app.py').read()\n"}
    test = "FILE: tests/test_calc.py\n```python\ndef test_last():\n    assert 'last = 2' in open('app.py').read()\n```\n"
    place = "FILE: app.py\n```python\n<<<<<<< SEARCH\n{}\n=======\nlast = 2\n>>>>>>> REPLACE\n```\n"
    prompts, stats = fake_model(monkeypatch, place.format("last = one") + test, place.format("last = 1"))
    status, detail, files = agent.develop(task, "fake", stats)
    assert status == "done" and stats["attempts"] == 2 and files["app.py"].endswith("value = 1\nlast = 2\n"), (detail, stats["log"])
    assert "not in app.py exactly once" in prompts[1]
    assert "last = one\nThe nearest lines in the file are:\nlast = 1\n" in prompts[1]
    assert "send only the places that still have to change" in prompts[1]


def test_develop_says_where_a_written_file_is_not_valid_python(repo, monkeypatch):
    broken = GOOD.replace("    return 2 * x\n", "    if x:\n\n    return 2 * x\n")
    prompts, stats = fake_model(monkeypatch, broken, GOOD)
    assert agent.develop(TASK, "fake", stats)[0] == "done" and stats["attempts"] == 2, stats["log"]
    assert ("meeting_notes/calc.py is not valid Python: expected an indented block after 'if' statement on line 2. The mistake is in "
            "or just above these lines:\ndef double(x):\n    if x:\n\n    return 2 * x\n") in prompts[1]


def test_develop_sets_changed_places_aside_that_break_the_file(repo, monkeypatch):
    rest = "".join(f"VALUE_{i} = {i}\n" for i in range(100))
    make_commit(repo, "meeting_notes/calc.py", rest + "\n\ndef double(x):\n    return x\n", "old", author=("O", "o@x"), committer=("O", "o@x"))
    place = "FILE: meeting_notes/calc.py\n```python\n<<<<<<< SEARCH\ndef double(x):\n    return x\n=======\n{}\n>>>>>>> REPLACE\n```\n"
    broken = place.format("def double(x):\n    return x\n\n\ndef double(x):\n=======\ndef double(x):\n    return 2 * x")
    test = GOOD[GOOD.index("FILE: tests"):]
    prompts, stats = fake_model(monkeypatch, broken + test, place.format("def double(x):\n    return 2 * x"))
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 2, (detail, stats["log"])
    assert files["meeting_notes/calc.py"] == rest + "\n\ndef double(x):\n    return 2 * x\n" and "tests/test_calc.py" in files
    shown, failure = prompts[1].split("## Your previous attempt failed")
    assert shown.count("def double(x):\n    return x\n") == 1 and "previous version of meeting_notes/calc.py" not in shown  # the original again
    assert "is not valid Python" in failure and "were set aside, because they broke it" in failure


def test_develop_names_the_earlier_feature_a_change_broke(repo, monkeypatch):
    make_commit(repo, "tests/test_old_double.py", "from meeting_notes.calc import double\n\ndef test_old():\n    assert double(1) == 2\n",
                "old test", author=("O", "o@x"), committer=("O", "o@x"))
    monkeypatch.setitem(agent.TEST_OWNERS, "tests/test_old_double.py", {"id": "R-90", "title": "Double one", "behaviour": "double(1) is 2", "check": "assert True\n"})
    breaks_old = GOOD.replace("return 2 * x", "return 2 * x if x != 1 else 0")
    answers = iter([breaks_old, GOOD])
    monkeypatch.setattr(agent, "chat", lambda model, prompt, attempt=1: (next(answers), {"eval_count": 10}))
    stats = {"model": "fake", "attempts": 0, "model_seconds": 0.0, "eval_seconds": 0.0,
             "prompt_tokens": 0, "output_tokens": 0, "log": []}
    status, detail, _ = agent.develop(TASK, "fake", stats)
    assert status == "done", (detail, stats["log"])
    assert "broke an existing feature that must keep working: R-90 Double one (double(1) is 2)" in stats["log"][0], stats["log"]


def test_develop_blocks_when_check_already_passes(repo, monkeypatch):
    task = {**TASK, "check": "assert True\n"}
    status, detail, _ = agent.develop(task, "fake", {"log": []})
    assert status == "blocked" and "already passes" in detail


def test_develop_stops_when_the_same_error_comes_back(repo, monkeypatch):
    make_commit(repo, "meeting_notes/greet.py", "def greet():\n    return 'Hello'\n", "old")
    task = {"id": "R-96", "title": "Greet", "why": "w", "deliverable": "d", "context": [], "needs": [], "test": "tests/test_greet.py",
            "files": ["meeting_notes/greet.py", "tests/test_greet.py"], "check": "from meeting_notes.greet import greet\nassert greet() == 'Hi'\n"}
    answer = lambda word: (f"FILE: meeting_notes/greet.py\n```python\ndef greet():\n    return '{word}'\n```\n"  # noqa: E731
                           "FILE: tests/test_greet.py\n```python\ndef test_x():\n    assert True\n```\n")

    def attempts(*words):
        answers = iter(map(answer, words))
        monkeypatch.setattr(agent, "chat", lambda model, prompt, attempt=1: (next(answers), {}))
        stats = {"model": "fake", "attempts": 0, "model_seconds": 0.0, "eval_seconds": 0.0, "prompt_tokens": 0, "output_tokens": 0, "log": []}
        status, detail, _ = agent.develop(task, "fake", stats)
        return status, stats["attempts"], detail[:30]

    assert attempts("Hey", "Hey", "Hi", "Hi") == ("blocked", 2, "still failing after 2 attempts")
    assert attempts("Hey", "Yo", "Yo", "Hi") == ("blocked", 3, "still failing after 3 attempts")
    assert attempts("it's", "it's", "Hi") == ("blocked", 2, "still failing after 2 attempts")  # not valid Python, twice
    assert attempts("Hey", "Yo", "Hey", "Yo") == ("blocked", 4, "still failing after 4 attempts")  # new errors: keep trying

    task |= {"files": ["tests/test_greet.py"], "check": (
        'import subprocess, sys\np = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_greet.py"], '
        'capture_output=True, text=True)\nassert p.returncode == 0 and " passed" in p.stdout, p.stdout\n')}
    answer = lambda word: f"FILE: tests/test_greet.py\n```python\ndef test_x():\n    assert '{word}' == 'Hi'\n```\n"  # noqa: E731
    assert attempts("Hey", "Hey", "Hi") == ("blocked", 2, "still failing after 2 attempts")  # the errors of the inner run count
    assert attempts("Hey", "Yo", "Hi")[:2] == ("done", 3)


def test_develop_may_update_an_old_test_that_checks_changed_behaviour(repo, monkeypatch):
    make_commit(repo, "meeting_notes/greet.py", 'def greet(name):\n    return "Hello"\n', "old", author=("O", "o@x"), committer=("O", "o@x"))
    make_commit(repo, "tests/test_greet_old.py", "from meeting_notes.greet import greet\n\ndef test_old():\n    assert greet('Priya') == 'Hello'\n",
                "old test", author=("O", "o@x"), committer=("O", "o@x"))
    task = {"id": "R-98", "title": "Greet by name", "why": "w", "deliverable": "d", "context": [], "needs": [],
            "files": ["meeting_notes/greet.py", "tests/test_greet_new.py"], "test": "tests/test_greet_new.py",
            "check": "from meeting_notes.greet import greet\nassert greet('Priya') == 'Hello, Priya!'\n"}
    impl = "FILE: meeting_notes/greet.py\n```python\ndef greet(name):\n    return f'Hello, {name}!'\n```\n"
    new_test = "FILE: tests/test_greet_new.py\n```python\nfrom meeting_notes.greet import greet\n\ndef test_new():\n    assert greet('Sam') == 'Hello, Sam!'\n```\n"
    old_fixed = "FILE: tests/test_greet_old.py\n```python\nfrom meeting_notes.greet import greet\n\ndef test_old():\n    assert greet('Priya').startswith('Hello')\n```\n"
    owner = {"id": "R-97", "title": "Greet people", "check": "from meeting_notes.greet import greet\nassert greet('Priya').startswith('Hello')\n"}
    monkeypatch.setitem(agent.TEST_OWNERS, "tests/test_greet_old.py", owner)
    new_stats = lambda: {"model": "fake", "attempts": 0, "model_seconds": 0.0, "eval_seconds": 0.0, "prompt_tokens": 0,  # noqa: E731
                         "output_tokens": 0, "log": []}
    prompts = []

    def chat(model, prompt, attempt=1):
        prompts.append(prompt)
        return next(answers), {}

    monkeypatch.setattr(agent, "chat", chat)
    # A slip in the app breaks the old test too, but is no reason to change it.
    tolerant = {**task, "check": "from meeting_notes.greet import greet\ntry:\n    assert greet('Priya') == 'Hello, Priya!'\nexcept NameError:\n    pass\n"}
    answers = iter([impl.replace("{name}", "{nam}") + new_test])
    assert agent.develop(tolerant, "fake", new_stats())[0] == "blocked"
    assert "The full test suite failed" in prompts[1] and "These existing tests now fail" not in prompts[1]
    # A slip in the model's own test does not hide that the old test has to change.
    prompts.clear()
    answers, stats = iter([impl + new_test.replace("'Sam'", "sam"), impl + new_test + old_fixed]), new_stats()
    status, detail, files = agent.develop(task, "fake", stats)
    assert status == "done" and stats["attempts"] == 2, (detail, stats["log"])
    assert "name 'sam' is not defined" in prompts[1] and "These existing tests now fail: tests/test_greet_old.py" in prompts[1]
    assert stats["updated_tests"] == ["tests/test_greet_old.py"]
    sha = agent.commit(task, files, stats, "fake", "local run")
    msg = subprocess.run(["git", "log", "-1", "--format=%B", sha], cwd=repo, capture_output=True, text=True).stdout
    assert "Updated existing tests for the changed behaviour: tests/test_greet_old.py" in msg
    assert "Original acceptance checks still pass: R-97" in msg
    changed = subprocess.run(["git", "show", "--name-only", "--format=", sha], cwd=repo, capture_output=True, text=True).stdout.split()
    assert sorted(changed) == ["meeting_notes/greet.py", "tests/test_greet_new.py", "tests/test_greet_old.py"]


def test_develop_replaces_a_proven_outdated_test_the_model_cannot_correct(repo, monkeypatch):
    old = ("from meeting_notes.greet import greet\n\n\ndef test_kept():\n    assert greet('Sam')\n\n\n"
           "def test_old():\n    assert greet('Priya') == 'Hello'\n")
    make_commit(repo, "meeting_notes/greet.py", 'def greet(name):\n    return "Hello"\n', "old", author=("O", "o@x"), committer=("O", "o@x"))
    make_commit(repo, "tests/test_greet_old.py", old, "old test", author=("O", "o@x"), committer=("O", "o@x"))
    task = {"id": "R-98", "title": "Greet by name", "why": "w", "deliverable": "d", "context": [], "needs": [],
            "files": ["meeting_notes/greet.py", "tests/test_greet_new.py"], "test": "tests/test_greet_new.py",
            "check": "from meeting_notes.greet import greet\nassert greet('Priya') == 'Hello, Priya!'\n"}
    owner = {"id": "R-97", "title": "Greet people", "check": "from meeting_notes.greet import greet\nassert greet('Priya').startswith('Hello')\n"}
    monkeypatch.setitem(agent.TEST_OWNERS, "tests/test_greet_old.py", owner)
    right = ("FILE: meeting_notes/greet.py\n```python\ndef greet(name):\n    return f'Hello, {name}!'\n```\n"
             "FILE: tests/test_greet_new.py\n```python\nfrom meeting_notes.greet import greet\n\ndef test_new():\n    assert greet('Sam') == 'Hello, Sam!'\n```\n")
    prompts, stats = fake_model(monkeypatch, right, right, f"FILE: tests/test_greet_old.py\n```python\n{old}```\n")
    status, detail, files = agent.develop(task, "fake", stats)
    assert status == "done" and stats["attempts"] == 3 and stats["replaced_tests"] == ["tests/test_greet_old.py"], (detail, stats["log"])
    assert "Only an older test is out of date" in prompts[2]
    text = files["tests/test_greet_old.py"]
    assert "def test_kept():" in text and "def test_old():" not in text and text.endswith(agent.as_test(owner, owner["check"]))
    sha = agent.commit(task, files, stats, "fake", "local run")
    msg = subprocess.run(["git", "log", "-1", "--format=%B", sha], cwd=repo, capture_output=True, text=True).stdout
    assert "what tests/test_greet_old.py expected is out of date" in msg and "Original acceptance checks still pass: R-97" in msg
    # Code without a test function: the whole file gives way.
    assert agent.with_check("x = 1\nassert x == 2\n", set(), owner) == agent.as_test(owner, owner["check"])


def test_backlog_is_consistent():
    """Every date has 7 main tasks plus reserves, unique IDs and test files, valid needs, allowed paths, valid checks."""
    import textwrap
    files = sorted((ops.ROOT / "backlog").glob("*.toml"))
    day = ops.WINDOW[0]
    assert [f.stem for f in files] == [str(day + dt.timedelta(days=i)) for i in range(26)]
    tasks = {}
    tests = {}
    for f in files:
        data = ops.load_backlog(f)
        assert data["date"] == f.stem and data["theme"]
        main = [t for t in data["tasks"] if not t["reserve"]]
        assert len(main) >= 7 and len(data["tasks"]) >= 9, f.name
        for t in data["tasks"]:
            assert t["id"] not in tasks, t["id"]
            tasks[t["id"]] = t
            for key in ("title", "objective", "behaviour", "hint", "files", "check"):
                assert t.get(key), (t["id"], key)
            assert t["complexity"] in ("S", "M"), t["id"]
            assert all(ops.ALLOWED.match(p) for p in t["files"] + t["context"]), t["id"]
            if t.get("test"):
                assert t["test"] in t["files"] and t["test"] not in tests, (t["id"], t["test"], tests.get(t["test"]))
                tests[t["test"]] = t["id"]
            compile("def test_acceptance():\n" + textwrap.indent(textwrap.dedent(t["check"]).strip(), "    "), t["id"], "exec")
    for t in tasks.values():
        for n in t["needs"]:
            assert n in tasks and not tasks[n]["reserve"], (t["id"], n)
            assert tasks[n]["date"] <= t["date"], (t["id"], n)


def test_backlog_index_lists_every_task():
    index = (ops.ROOT / "backlog" / "README.md").read_text(encoding="utf-8")
    for f in sorted((ops.ROOT / "backlog").glob("*.toml")):
        for t in ops.load_backlog(f)["tasks"]:
            assert f"| {t['id']}" in index and t["title"] in index, t["id"]


def test_develop_says_by_evidence_that_only_an_older_test_is_out_of_date(repo, monkeypatch):
    make_commit(repo, "meeting_notes/calc.py", "def double(x):\n    return x\n", "old", author=("O", "o@x"), committer=("O", "o@x"))
    make_commit(repo, "tests/test_calc_old.py", "from meeting_notes.calc import double\n\ndef test_old():\n    assert double(1) == 1\n\n"
                "def test_zero():\n    assert double(0) == 0\n", "old test", author=("O", "o@x"), committer=("O", "o@x"))
    owner = {"id": "R-90", "title": "Zero", "check": "from meeting_notes.calc import double\nassert double(0) == 0\n"}
    monkeypatch.setitem(agent.TEST_OWNERS, "tests/test_calc_old.py", owner)
    less = "FILE: tests/test_calc_old.py\n```python\nfrom meeting_notes.calc import double\n\ndef test_two():\n    assert double(1) == 2\n```\n"
    fixed = less.replace("== 2\n", "== 2\n\ndef test_zero():\n    assert double(0) == 0\n")
    prompts, stats = fake_model(monkeypatch, GOOD, GOOD, GOOD.replace("2 * x", "3 * x") + less, fixed)
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 4, (detail, stats["log"])
    assert "Otherwise fix your code" in prompts[1] and "Otherwise fix your code" not in prompts[2]  # first its own judgement
    assert "original checks of R-90 still pass, too. Only an older test is out of date" in prompts[2]
    for prompt in prompts[2:]:  # the finished code is locked
        assert prompt.endswith("Files you may write: tests/test_calc_old.py (complete file)"), prompt[-200:]
    assert "lost these tests: test_old, test_zero" in prompts[3] and "assert double(1) == 1" in prompts[3]  # the original again
    assert "return 2 * x" in files["meeting_notes/calc.py"] and "def test_two" in files["tests/test_calc_old.py"]
    assert stats["updated_tests"] == ["tests/test_calc_old.py"] and stats["original_checks"] == ["R-90"]
    # When the original check of the older task fails, too, the code is wrong and nothing is said about the test.
    git(repo, "checkout", "-q", "--", ".")
    git(repo, "clean", "-fdq")
    monkeypatch.setitem(agent.TEST_OWNERS, "tests/test_calc_old.py", {**owner, "check": "from meeting_notes.calc import double\nassert double(1) == 1\n"})
    prompts, stats = fake_model(monkeypatch, GOOD, GOOD, GOOD)
    assert agent.develop(TASK, "fake", stats)[0] == "blocked" and stats["attempts"] == 2, stats["log"]


def test_develop_says_so_too_when_its_own_test_failed_at_first(repo, monkeypatch):
    make_commit(repo, "meeting_notes/calc.py", "def double(x):\n    return x\n", "old", author=("O", "o@x"), committer=("O", "o@x"))
    old = "from meeting_notes.calc import double\n\ndef test_old():\n    assert double(1) == 1\n"
    make_commit(repo, "tests/test_a_old.py", old, "old test", author=("O", "o@x"), committer=("O", "o@x"))
    monkeypatch.setitem(agent.TEST_OWNERS, "tests/test_a_old.py", {"id": "R-90", "title": "Zero", "check": "from meeting_notes.calc import double\nassert double(0) == 0\n"})
    prompts, stats = fake_model(monkeypatch, GOOD.replace("== 6", "== 7"), GOOD, "FILE: tests/test_a_old.py\n```python\n" + old.replace("== 1", "== 2") + "```\n")
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 3 and stats["updated_tests"] == ["tests/test_a_old.py"], (detail, stats["log"])
    assert "Only an older test is out of date" in prompts[2] and prompts[2].endswith("Files you may write: tests/test_a_old.py (complete file)")


def test_summarize_keeps_only_the_failing_lines():
    out = "The acceptance check failed:\n=== FAILURES ===\n    def test_x():\n>       assert f(1) == 2\nE       assert 3 == 2\n\nsome/path.py:9: AssertionError\nFAILED x.py::test_x"
    assert agent.summarize(out) == ("The acceptance check failed:\n>       assert f(1) == 2\nE       assert 3 == 2\nFAILED x.py::test_x")
    assert agent.summarize("No usable FILE blocks were found.") == "No usable FILE blocks were found."


def test_develop_refuses_an_old_test_edit_that_breaks_its_original_requirement(repo, monkeypatch):
    make_commit(repo, "meeting_notes/greet.py", 'def greet(name):\n    return "Hello"\n', "old", author=("O", "o@x"), committer=("O", "o@x"))
    make_commit(repo, "tests/test_greet_old.py", "from meeting_notes.greet import greet\n\ndef test_old():\n    assert greet('Priya') == 'Hello'\n",
                "old test", author=("O", "o@x"), committer=("O", "o@x"))
    monkeypatch.setitem(agent.TEST_OWNERS, "tests/test_greet_old.py", {"id": "R-97", "title": "Greet people",
                        "check": "from meeting_notes.greet import greet\nassert greet('Priya') == 'Hello'\n"})
    task = {"id": "R-98", "title": "Greet by name", "why": "w", "deliverable": "d", "context": [], "needs": [],
            "files": ["meeting_notes/greet.py", "tests/test_greet_new.py"], "test": "tests/test_greet_new.py",
            "check": "from meeting_notes.greet import greet\nassert greet('Priya') == 'Hello, Priya!'\n"}
    impl = "FILE: meeting_notes/greet.py\n```python\ndef greet(name):\n    return f'Hello, {name}!'\n```\n"
    new_test = "FILE: tests/test_greet_new.py\n```python\nfrom meeting_notes.greet import greet\n\ndef test_new():\n    assert greet('Sam') == 'Hello, Sam!'\n```\n"
    weakened = "FILE: tests/test_greet_old.py\n```python\ndef test_old():\n    assert True\n```\n"
    monkeypatch.setattr(agent, "chat", lambda model, prompt, attempt=1: (impl + new_test + weakened, {}))
    stats = {"model": "fake", "attempts": 0, "model_seconds": 0.0, "eval_seconds": 0.0, "prompt_tokens": 0, "output_tokens": 0, "log": []}
    status, detail, files = agent.develop(task, "fake", stats)
    assert status == "blocked" and files == {}
    assert any("breaks the original requirement of task R-97" in line for line in stats["log"]), stats["log"]
    assert (repo / "tests/test_greet_old.py").read_text().endswith("== 'Hello'\n")


def test_summarize_surfaces_streamlit_app_errors():
    dump = 'The acceptance check failed:\nE   AssertionError: <AppTest _tree={0: Exception(message="name \'st\' is not defined", stack_trace=[...])}>'
    lines = agent.summarize(dump).splitlines()
    assert lines[1] == "The app raised: name 'st' is not defined"
    assert "import streamlit as st" in lines[-1]
    assert "`SAMPLES` is used but never defined or imported" in agent.summarize("x\nE   NameError: name 'SAMPLES' is not defined")
    crash = ("x\n>       [b for b in at.button if b.label == \"Go\"][0]\nE       IndexError: list index out of range\n"
             "2026-12-21 18:00:57.776 Uncaught app execution\nTraceback (most recent call last):\n"
             f"  File \"{agent.ROOT / 'app.py'}\", line 34, in <module>\n    if source == 'x':\n"
             "NameError: name 'source' is not defined")
    assert agent.summarize(crash).splitlines()[1] == ("The app raised: NameError: name 'source' is not defined "
                                                      "(in app.py, line 34, in <module>: if source == 'x':)")
    closure = ("x\nE   AssertionError: [\"name 'render_results' is not defined\"]\nUncaught app execution\nTraceback (most recent call last):\n"
               "  File \"C:/T/tmpab12/c84dd9b3f77575ec685aaf7ffc3952ef\", line 2, in page\n    render_results(notes)\n"
               "NameError: name 'render_results' is not defined")
    assert "Move the imports and data it uses inside that function" in agent.summarize(closure)
    case = "x\nE           AssertionError: at most 5 sentences\nE           assert 'at most 5 sentences' in \"At most 5 sentences.\""
    assert "exact text 'at most 5 sentences' must appear, with the same letter case" in agent.summarize(case)
    case = "x\nE       AssertionError: assert ('confirmed' in 'Confirmed choices.')"
    assert "exact text 'confirmed' must appear" in agent.summarize(case)
    warn = 'x\n  tests/t.py:13: SyntaxWarning: "\\u" is an invalid escape sequence.\nE   assert 1 == 2'
    assert "SyntaxWarning" in agent.summarize(warn)
    missing = ('x\n>       [b for b in at.button if b.label == "Use this sample"][0].click().run()\n'
               'E       IndexError: list index out of range')
    assert "no button labelled 'Use this sample'" in agent.summarize(missing)


def test_summarize_reads_the_output_of_a_check_that_runs_pytest_itself():
    inner = ("F    [100%]\n=== FAILURES ===\n    def test_a():\n>       [b for b in at.button if b.label == 'Create'][0]\n"
             "E       IndexError: list index out of range\n\n--- Captured stderr call ---\n" + "WARNING missing ScriptRunContext!\n" * 30
             + "    def test_b():\n>       assert rows == 2\nE       assert 1 == 2\n")
    outer = "The acceptance check failed:\n>       assert p.returncode == 0, p.stdout\nE       AssertionError: " + inner.replace("\n", "\nE         ")
    text = agent.summarize(outer)
    assert "IndexError: list index out of range" in text and "assert 1 == 2" in text and "ScriptRunContext" not in text
    assert "the app shows no button labelled 'Create'" in text


def test_summarize_names_the_lines_that_draw_an_element_twice(repo):
    agent.write_all({"app.py": "import streamlit as st\nst.button('Go')\nst.button('Stop')\nst.markdown('- ' + a)\nst.markdown('- ' + b)\n",
                     "meeting_notes/ui_edit.py": "def page(st, i):\n    down = st.button(f'Down {i}', key=f'd{i}')\n"
                     "    if i and st.button(f'Down {i}', key=f'd{i}'):\n        pass\n"})
    text = agent.summarize("The acceptance check failed:\nE   the page shows an error: ['There are multiple elements with the same `key=...")
    assert "meeting_notes/ui_edit.py, line 2: down = st.button(f'Down {i}', key=f'd{i}')" in text
    assert "meeting_notes/ui_edit.py, line 3: if i and" in text and "'Go'" not in text and "markdown" not in text
    assert "twice" not in agent.summarize("The acceptance check failed:\nE   assert 1 == 2")


def test_summarize_explains_a_page_that_never_finishes(repo):
    text = agent.summarize("The acceptance check failed:\nE   RuntimeError: AppTest script run timed out after 20(s)")
    assert "every run" in text and "st.rerun()" in text
    missing = """>       assert at.session_state['notes'].summary\nE       KeyError: 'st.session_state has no key "notes". Did you forget to initialize it?'"""
    assert ".click().run(" in agent.summarize("The acceptance check failed:\n" + missing)
    assert "assert not at.exception" in agent.summarize("The acceptance check failed:\nE   AssertionError: assert ElementList() is None")
    assert "def test_journey(monkeypatch):" in agent.summarize("The acceptance check failed:\nE   AttributeError: module 'streamlit.testing.v1' has no attribute 'MonkeyPatch'")


def test_functions_move_above_the_line_that_needs_them():
    head, call = "import st\n\nready = True\n", "# start\nif ready:\n    go(1)\n"
    go, show = "@st.dialog('x')\ndef go(n):\n    show(n)\n", "def show(n):\n    st.write(n)\n"
    assert agent.with_functions_first(f"{head}{call}\n\n{go}\n\n{show}\n\nst.write('end')\n") == f"{head}\n\n{go}\n\n{show}\n\n{call}\n\nst.write('end')\n"
    for right in (f"{head}\n\n{go}\n\n{show}\n\n{call}", f"{show}\n\nclass A:\n    def a(self):\n        late()\n\n\ndef late():\n    return 1\n", "def broken(:\n"):
        assert agent.with_functions_first(right) == right
    use, late = "def go():\n    st.write(now())\n", "from clock import now"
    moved = agent.with_functions_first(f"{head}\n\n{use}\n\ngo()\n{late}\nst.write(now())\n")
    assert moved.index(late) < moved.index("\ngo()") and moved.count(late) == 1 and moved.endswith("go()\nst.write(now())\n"), moved
    for right in (f"{head}{late}\n\n\n{use}\n\ngo()\n{late}\n", f"{head}\n\n{use}\n\nif ready:\n    {late}\n    go()\n"):
        assert agent.with_functions_first(right) == right


def test_needless_imports_go():
    code = ('"""Page."""\nfrom __future__ import annotations\nimport os\nimport re\nimport re\nfrom streamlit.testing.v1 import AppTest\n'
            "from typing import (\n    Any,\n    Union,\n)\nimport streamlit as st; import json\nfrom meeting_notes.quotes import normalize\n\n"
            "st.write(re.sub('a', 'b', 'c'))  # Any text\n")
    module = agent.without_needless_imports("meeting_notes/ui_x.py", code)
    assert module == code.replace("import os\n", "").replace("import re\nimport re\n", "import re\n").replace("from streamlit.testing.v1 import AppTest\n", "")
    assert agent.without_needless_imports("app.py", code) == module.replace("from meeting_notes.quotes import normalize\n", "")
    assert agent.without_needless_imports("app.py", "import os\nif:\n") == "import os\nif:\n"


def test_a_forgotten_import_is_added_if_only_one_line_can_be_meant(repo, monkeypatch):
    make_commit(repo, "meeting_notes/speakers.py", "def split_turns(text):\n    return []\n\n\ndef clean(text):\n    return text\n", "a")
    make_commit(repo, "meeting_notes/inputs.py", "def clean(text):\n    return text\n", "b")
    code = ("import os\n\n\ndef turns(text, limit=3):\n    try:\n        rows = [re.sub(' ', '', row) for row in split_turns(text)]\n"
            "    except ValueError as e:\n        raise e\n    return rows[:limit], os.sep, {0}\n")
    assert agent.with_missing_imports(code.format("print")) == code.format("print").replace(
        "import os\n", "import os\nimport re\nfrom meeting_notes.speakers import split_turns\n")
    whole = agent.with_missing_imports(code.format("clean, nowhere"))  # clean has two homes, nowhere has none
    assert "clean\n" not in whole.split("def ")[0] and "nowhere" not in whole.split("def ")[0]
    assert agent.with_missing_imports("def broken(:\n") == "def broken(:\n"
    inside = "def a(text):\n    from meeting_notes.speakers import split_turns\n    return split_turns(text)\n"  # serves only a()
    assert agent.with_missing_imports(inside) == inside
    both = agent.with_missing_imports(inside + "\n\ndef b(text):\n    return split_turns(text)\n")
    assert both.startswith("from meeting_notes.speakers import split_turns\n") and both.count("import split_turns") == 2
    assert agent.with_missing_imports("import os\n\nprint(meeting_notes.__version__, os.sep)\n").startswith("import os\nimport meeting_notes\n")
    prompts, stats = fake_model(monkeypatch, GOOD.replace("from meeting_notes.calc import double\n\n", ""))
    status, detail, files = agent.develop(TASK, "fake", stats)
    assert status == "done" and stats["attempts"] == 1, (detail, stats["log"])
    assert files["tests/test_calc.py"].startswith("from meeting_notes.calc import double\n")


def test_summarize_names_the_missing_import_and_its_file(repo):
    make_commit(repo, "meeting_notes/speakers.py", "def split_turns(text):\n    return []\n", "a")
    out = agent.summarize("x\nE       NameError: name 'split_turns' is not defined\nmeeting_notes\\reconcile.py:55: NameError")
    assert out.splitlines()[-1] == ("Hint: `split_turns` is used but never defined or imported in meeting_notes/reconcile.py. "
                                    "Add this line at the top of that file: from meeting_notes.speakers import split_turns")
    assert [agent.import_line(n) for n in ("re", "Any", "AppTest", "nowhere")] == [
        "import re", "from typing import Any", "from streamlit.testing.v1 import AppTest", ""]
    out = agent.summarize("x\n>   at = AppTest.from_function(page).run()\nE   AssertionError: [\"name 'split_turns' is not defined\"]")
    assert out.count("Hint:") == 1 and out.endswith("inside that function: from meeting_notes.speakers import split_turns.")


def test_candidates_put_todays_tasks_and_what_they_need_first():
    t = lambda i, r=False, needs=(): {"id": i, "reserve": r, "needs": list(needs)}
    today = {"tasks": [t("T2-1", needs=["T1-3"]), t("T2-R1", True)]}
    earlier = [{"tasks": [t("T1-1"), t("T1-2"), t("T1-3", needs=["T1-2"]), t("T1-R1", True)]}]
    assert [x["id"] for x in agent.candidates(today, earlier)] == ["T1-2", "T1-3", "T2-1", "T1-1", "T2-R1", "T1-R1"]


def main_tasks():
    return {t["id"]: t for f in (ops.ROOT / "backlog").glob("2027-*.toml") for t in ops.load_backlog(f)["tasks"]
            if not t["reserve"]}


def test_readme_matches_the_planned_release_state():
    text = (ops.ROOT / "README.md").read_text(encoding="utf-8")
    assert ops.render_readme(text, ops.readme_blocks(ops.load_release())) == text, "README is out of sync with release.toml"
    assert not ops.link_problems(["README.md", "docs/development.md"])


def test_release_toml_names_real_main_tasks_and_every_date():
    cfg, tasks = ops.load_release(), main_tasks()
    ids = ([i for f in cfg["feature"] for i in f["core"] + f["extra"]] + [i for p in cfg["privacy"] for i in p["tasks"]]
           + [i for g in cfg["guide"] for i in g["tasks"]] + cfg["usage"]["fake_model"] + cfg["usage"]["python_api"])
    assert not [i for i in ids if i not in tasks], "unknown or reserve task IDs in release.toml"
    assert [d for s in cfg["stage"] for d in s["dates"]] == sorted({t["date"] for t in tasks.values()})


def test_release_readme_marks_only_verified_features():
    cfg, tasks = ops.load_release(), main_tasks()
    feature = {f["name"]: f for f in cfg["feature"]}
    verified = set(tasks) - {feature["Export"]["extra"][0], feature["Transcript input"]["core"][0], "T0208-08"}
    b = ops.readme_blocks(cfg, {"verified": verified, "released": True, "url": "https://example.invalid/release"})
    status = {line.split(" | ")[0][2:]: line.rsplit(" | ", 1)[1][:-2] for line in b["features"].splitlines()
              if line.startswith("| ") and not line.startswith("| Feature")}
    assert status["Local models"] == "Available"
    assert status["Export"] == "Partly available" and tasks[feature["Export"]["extra"][0]]["title"] in b["features"]
    assert status["Transcript input"] == "Not included in version 1.0.0"
    assert "release-1.0.0" in b["badges"] and "Version 1.0.0, released 14 February 2027." in b["status"]
    assert "archive/refs/tags/v1.0.0.zip" in b["install"] and b["screenshots"] == ""  # placeholder removed
    in_place, _, not_yet = b["privacy"].partition("**Not yet implemented**")
    assert "talks only to an Ollama server" in not_yet and "talks only to an Ollama server" not in in_place  # T0208-08
    assert "neutralise cells" in in_place
    assert "Pull requests are welcome" in b["prs"] and "Partly done" in b["roadmap"]
    readme = ops.render_readme((ops.ROOT / "README.md").read_text(encoding="utf-8"), b)
    assert "planned" not in readme.lower() and "will be added" not in readme
    assert "Download the notes" in b["steps"] and "planned format" not in b["example-note"]
    no_export = ops.readme_blocks(cfg, {"verified": set(tasks) - {feature["Export"]["core"][0]}, "released": True, "url": "u"})
    assert "Download" not in no_export["steps"] and "show the planned format" in no_export["example-note"]
    snapshot = ops.readme_blocks(cfg, {"verified": verified, "released": False, "url": ""})
    assert "development%20snapshot" in snapshot["badges"] and "There is no 1.0.0 release yet" in snapshot["install"]


def test_version_and_link_checks(tmp_path):
    (tmp_path / "meeting_notes").mkdir()
    (tmp_path / "meeting_notes" / "__init__.py").write_text("__version__ = '1.0.0'\n")
    assert ops.read_version(tmp_path) == "1.0.0"  # single quotes, as the version task asks
    (tmp_path / "a.md").write_text("# Top\n\n[ok](#top) [gone](missing.md) [bad](a.md#nowhere) [web](https://x.invalid)\n")
    assert ops.link_problems(["a.md"], tmp_path) == ["a.md: missing.md (missing file)", "a.md: a.md#nowhere (missing heading)"]


def test_an_already_satisfied_task_unblocks_its_dependents_without_a_commit(repo, monkeypatch):
    (repo / "backlog").mkdir()
    task = '[[tasks]]\nid = "{}"\ntitle = "t"\nfiles = ["meeting_notes/calc.py", "tests/test_calc.py"]\ntest = "tests/test_calc.py"\nneeds = {}\ncheck = \'\'\'{}\'\'\'\n'
    (repo / "backlog" / "2027-01-20.toml").write_text('date = "2027-01-20"\n' + task.format("T-1", "[]", "assert True")
                                                      + task.format("T-2", '["T-1"]', TASK["check"]))
    monkeypatch.setattr(agent, "chat", lambda model, prompt, attempt=1: (GOOD, {"eval_count": 1}))
    monkeypatch.setattr(agent, "environment", lambda model: "test")
    monkeypatch.setattr(agent.sys, "argv", ["agent.py", "--backlog", "backlog/2027-01-20.toml", "--date", "2027-01-20",
                                            "--model", "fake", "--out", str(repo / "out.json")])
    agent.main()
    out = json.loads((repo / "out.json").read_text())
    assert [(r["id"], r["status"]) for r in out["results"]] == [("T-1", "already satisfied"), ("T-2", "done")]
    assert ops.done_ids("HEAD") == {"T-2"}  # no empty commit for T-1


def test_summarize_says_where_a_wrongly_imported_name_lives(repo):
    make_commit(repo, "meeting_notes/speakers.py", "def split_turns(t):\n    return []\n", "x")
    out = agent.summarize("x\nE   ImportError: cannot import name 'split_turns' from 'meeting_notes.chunking'")
    assert out.endswith("Hint: import split_turns from meeting_notes.speakers.")
    make_commit(repo, "meeting_notes/decisions.py", "def keep(d):\n    def is_unclear(d):\n        return False\n    return is_unclear(d)\n", "y")
    out = agent.summarize("x\nE   ImportError: cannot import name 'is_unclear' from 'meeting_notes.decisions' (C:\\x\\decisions.py)")
    assert "is_unclear stands inside another function of meeting_notes/decisions.py" in out


@pytest.mark.skipif(not agent.LIMIT, reason="prlimit exists only on Linux")
def test_run_ends_a_program_that_fills_the_memory(repo):
    rc, out = agent.run([agent.PY, "-c", "rows = []\nwhile True: rows.append(bytearray(10**8))"], timeout=60)
    assert rc == 1 and "MemoryError" in out


def test_summarize_explains_a_missing_group():
    text = agent.summarize("The acceptance check failed:\n>   word = m.group(1)\nE   IndexError: no such group")
    assert text.endswith("Write group() for the whole match.") and "Hint" not in agent.summarize("x\nE   IndexError: list index out of range")


def test_summarize_names_the_loop_that_feeds_itself(repo):
    agent.write_all({"meeting_notes/parsing.py": "def clean(data):\n    for entry in data['items']:\n        if entry:\n"
                     "            data['items'].append(entry.copy())\n    for entry in data['items'][:]:\n        data['items'].append(entry)\n"})
    for error in ("object type name: MemoryError", "timed out after 600s: something never ends, for example a loop"):
        text = agent.summarize("The acceptance check failed:\n" + error)
        assert "meeting_notes/parsing.py, line 4: data['items'].append(entry.copy())" in text and "line 6" not in text
    assert "never ends" not in agent.summarize("The acceptance check failed:\nE   assert 1 == 2")


def test_a_change_block_with_two_dividing_lines_is_explained():
    old = "a = 1\nb = 2\n"
    new, _ = agent.merge("app.py", old, "<<<<<<< SEARCH\na = 1\n=======\na = 3\n=======\na = 4\n>>>>>>> REPLACE\n")
    assert "exactly one line =======" in agent.syntax_error({"app.py": new})
    assert "=======" not in agent.syntax_error({"app.py": "a = (\n"})


def test_run_keeps_the_error_that_comes_before_a_long_trace(repo):
    rc, out = agent.run([agent.PY, "-c", "import sys; print('E   the real error'); print('trace ' * 5000, file=sys.stderr); sys.exit(1)"])
    assert rc == 1 and "the real error" in agent.summarize("x\n" + out)


def test_a_crashed_page_fails_the_check(tmp_path):
    """A check that looks at one widget must still fail when the rest of the page has crashed."""
    app = tmp_path / "app.py"
    app.write_text('import streamlit as st\nst.title("Hi")\nst.write(st.session_state["missing"])\n', encoding="utf-8")
    check = (f"from streamlit.testing.v1 import AppTest\nat = AppTest.from_file({str(app)!r}).run(timeout=60)\n"
             'assert at.title[0].value == "Hi"')
    rc, out = agent.acceptance({"check": check})
    assert rc != 0 and "the page shows an error" in out
    app.write_text('import streamlit as st\nst.title("Hi")\n', encoding="utf-8")
    rc, out = agent.acceptance({"check": check})
    assert rc == 0, out


def test_two_endless_pages_stop_the_test_run(tmp_path):
    """Each of them costs a minute, and the list of failures must still name them."""
    (tmp_path / "conftest.py").write_text((agent.ROOT / "tests" / "conftest.py").read_text(encoding="utf-8"), encoding="utf-8")
    endless = "\n".join(f"def test_{n}():\n    raise RuntimeError('AppTest script run timed out after 60(s)')\n" for n in range(5))
    (tmp_path / "test_pages.py").write_text(endless, encoding="utf-8")
    (tmp_path / "pytest.ini").write_text("[pytest]\n", encoding="utf-8")
    rc, out = agent.run([agent.PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-c", str(tmp_path / "pytest.ini"),
                         "--rootdir", str(tmp_path), str(tmp_path)])
    assert rc == 1 and "2 failed" in out and out.count("FAILED ") == 2 and "two pages never finish" in out, out


def test_a_test_that_changes_the_folder_cannot_affect_the_next_one(tmp_path):
    (tmp_path / "conftest.py").write_text((agent.ROOT / "tests" / "conftest.py").read_text(encoding="utf-8"), encoding="utf-8")
    (tmp_path / "test_folder.py").write_text(
        "import os\nSTART = os.getcwd()\n\n\ndef test_a(tmp_path):\n    os.chdir(tmp_path)\n\n\n"
        "def test_b():\n    assert os.getcwd() == START\n", encoding="utf-8")
    (tmp_path / "pytest.ini").write_text("[pytest]\n", encoding="utf-8")
    rc, out = agent.run([agent.PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-c", str(tmp_path / "pytest.ini"),
                         "--rootdir", str(tmp_path), str(tmp_path)])
    assert rc == 0, out


def test_an_answer_that_repeats_the_same_lines_is_cut():
    start, block = "FILE: meeting_notes/a.py\n```python\ndef drop(notes):\n", "    for item in notes:\n        pass\n\n"
    assert agent.without_runaway(start + block * 7) is None
    assert agent.without_runaway(start + block * 8 + "    for") == (start + block).rstrip() + "\n```\n"
    assert agent.without_runaway(start + "    x = [\n" + "        0,\n" * 7 + "    ]\n") is None


def test_json_files_of_the_model():
    """A bracket too many at the end is cut; every other mistake is reported with its file and lines."""
    good = '{"name": "a", "transcript": {"welcome": ["Mia: Hi."]}}'
    assert agent.without_extra_brackets(good + "\n}\n") == agent.without_extra_brackets(good) == good + "\n"
    assert agent.without_extra_brackets(good + "\n{}") == good + "\n{}\n" and agent.without_extra_brackets('{"a": 1') == '{"a": 1\n'
    assert agent.syntax_error({"evaluation/cases/a.json": good}) == ""
    said = agent.syntax_error({"evaluation/cases/a.json": '{"name": "a",\n "words": ["b" "c"]}'})
    assert said.startswith("evaluation/cases/a.json is not valid JSON: Expecting ',' delimiter.") and '["b" "c"]' in said
    assert agent.STUCK.match(said)


def test_develop_repairs_a_json_file_on_every_attempt(repo, monkeypatch):
    """The first answer has a real mistake in the file, the second one bracket too many."""
    task = {**TASK, "files": ["evaluation/cases/a.json", "tests/test_calc.py"],
            "check": "import json\nassert json.load(open('evaluation/cases/a.json'))['n'] == 4\n"}
    test = ("FILE: tests/test_calc.py\n```python\nimport json\n\ndef test_case():\n"
            "    assert json.load(open('evaluation/cases/a.json'))['n'] == 4\n```\n")
    _, stats = fake_model(monkeypatch, *(f"FILE: evaluation/cases/a.json\n```json\n{t}\n```\n{test}" for t in ('{"n" 4}', '{"n": 4}\n}')))
    status, detail, files = agent.develop(task, "fake", stats)
    assert status == "done" and stats["attempts"] == 2, (detail, stats["log"])
    assert "evaluation/cases/a.json is not valid JSON" in stats["log"][0] and files["evaluation/cases/a.json"] == '{"n": 4}\n'


def test_chat_stops_an_answer_that_keeps_writing_tests(repo, monkeypatch):
    class Model(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            self.rfile.read(int(self.headers["Content-Length"]))
            self.send_response(200)
            self.end_headers()
            for line in answer:
                self.wfile.write(json.dumps(line).encode() + b"\n")

        def log_message(self, *args):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Model)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setattr(agent, "OLLAMA", f"http://127.0.0.1:{server.server_port}")
    monkeypatch.setitem(agent._capabilities, "m", [])

    def stream(text, end={"message": {"content": ""}, "done": True, "eval_count": 7}):
        return [{"message": {"content": text[i:i + 5]}, "done": False} for i in range(0, len(text), 5)] + ([end] if end else [])

    test = "@pytest.mark.parametrize(\n    'n', [1],\n)\ndef test_{}(n):\n    assert n\n\n\n"
    code = "FILE: meeting_notes/calc.py\n```python\nX = 1\n```\n\n"
    long = code + "FILE: tests/test_new.py\n```python\nimport pytest\n\n\n" + "".join(test.format(i) for i in range(60))
    try:
        answer = stream(GOOD)
        assert agent.chat("m", "p") == (GOOD, answer[-1])
        answer = stream(long)
        text, meta = agent.chat("m", "p")
        files = agent.parse_files(text)
        assert files["meeting_notes/calc.py"] == "X = 1\n" and 0 < meta["eval_count"] < len(answer) / 5
        names = [n.name for n in ast.parse(files["tests/test_new.py"]).body if isinstance(n, ast.FunctionDef)]
        assert names == ["test_0", "test_1", "test_2", "test_3"]
        old = "import pytest\n\n\n" + "".join(test.format(i) for i in range(60))  # a file that already has them keeps them
        (repo / "tests").mkdir(exist_ok=True)
        (repo / "tests" / "test_new.py").write_text(old, encoding="utf-8")
        answer = stream(long + "```\n")
        assert agent.chat("m", "p")[0] == long + "```\n"
        for answer, message in ((stream(GOOD, None), "broke off"), ([{"error": "out of memory"}], "out of memory")):
            with pytest.raises(RuntimeError, match=message):
                agent.chat("m", "p")
    finally:
        server.shutdown()


def test_merge_combines_changes_of_one_place_that_are_all_based_on_the_original():
    old = "def one(x):\n    try:\n        a = ask(x, old())\n    except E:\n        a = ask(x, old())\n    return a\n\n\ndef two():\n    pass\n"
    change = lambda *edits: agent.merge("meeting_notes/a.py", old, "".join(  # noqa: E731
        f"<<<<<<< SEARCH\n{find}\n=======\n{put}\n>>>>>>> REPLACE\n" for find, put in edits))
    whole, start = old[:old.index("\n\n\n")], "def one(x):\n    try:\n        a = ask(x, old())"
    both = (old.replace("old()", "new()"), "")
    wrong_end = f"<<<<<<< SEARCH\n{whole}\n=======\n{whole.replace('old', 'new')}\n>>>>>>> SEARCH\n"
    assert agent.merge("meeting_notes/a.py", old, wrong_end) == both  # the word after the end marker does not matter
    assert change((start, start.replace("old", "new")), (whole, whole.replace("old", "new"))) == both  # the wider change counts
    assert change((whole, whole.replace("old", "new")), (start, start.replace("old", "new"))) == both  # already there
    three = ("def two():", "def three():\n    pass\n\n\ndef two():")
    assert change(three, (three[0], three[1].replace("three", "four")))[0].count("def ") == 4  # two new functions at one place
    text, note = change((start, start.replace("old", "new")), ("        a = ask(x, old())\n    except E:", "        a = 1\n    except F:"))
    assert text == old.replace("old()", "new()", 1) and "not in meeting_notes/a.py exactly once" in note  # they only overlap


def test_a_change_in_another_function_than_the_task_names_is_reported():
    old = "def clean_notes(n):\n    return n\n\n\ndef generate_notes(n):\n    return n\n"
    task = {"behaviour": "clean_notes sorts the notes.", "hint": "Use sort_notes from meeting_notes.order."}
    wrong, right = (old.replace(f"def {name}(n):\n    return n", f"def {name}(n):\n    return sort_notes(n)")
                    for name in ("generate_notes", "clean_notes"))
    note = agent.elsewhere(task, "meeting_notes/a.py", old, wrong)
    assert "your change is in generate_notes, but the task is about clean_notes" in note
    assert note.endswith("These are the last lines of clean_notes:\ndef clean_notes(n):\n    return n")
    assert agent.elsewhere(task, "meeting_notes/a.py", old, right) == ""
    assert agent.elsewhere(task, "meeting_notes/a.py", old, old + "\n\ndef more():\n    pass\n") == ""  # only something new
    assert agent.elsewhere({"behaviour": "The page shows the notes."}, "meeting_notes/a.py", old, wrong) == ""  # names none
    assert agent.elsewhere(task, "meeting_notes/a.py", old, "def broken(") == ""


def test_a_function_that_another_module_has_is_imported_not_copied(repo):
    agent.write_all({"meeting_notes/speakers.py": "def split_turns(text):\n    return []\n", "meeting_notes/quotes.py": "X = 1\n"})
    before = {"meeting_notes/quotes.py": "X = 1\n"}
    copy = "X = 1\n\n\ndef split_turns(text):\n    return []\n"
    note = agent.twin_function({"meeting_notes/quotes.py": copy}, before)
    assert note.endswith("add the line from meeting_notes.speakers import split_turns"), note
    assert agent.twin_function({"meeting_notes/quotes.py": "from meeting_notes.speakers import split_turns\n\n\ndef find(q):\n    pass\n"}, before) == ""
    assert agent.twin_function({"meeting_notes/quotes.py": copy}, {"meeting_notes/quotes.py": copy}) == ""  # it was there before
    moved = {"meeting_notes/quotes.py": copy, "meeting_notes/speakers.py": "from meeting_notes.quotes import split_turns\n"}
    assert agent.twin_function(moved, before) == "" and agent.twin_function({"tests/test_a.py": copy}, before) == ""
    # Its own MeetingNotes, ActionItem and Decision: the next step then failed on an object that only looked like the notes.
    agent.write_all({"meeting_notes/models.py": "class MeetingNotes:\n    pass\n\n\nclass Decision:\n    pass\n"})
    classes = "def drop(notes):\n    return MeetingNotes()\n\n\nclass MeetingNotes:\n    pass\n\n\nclass Decision:\n    pass\n"
    note = agent.twin_function({"meeting_notes/injection.py": classes}, {"meeting_notes/injection.py": None}).splitlines()
    assert len(note) == 2 and "already has this class" in note[0] and note[1].endswith("from meeting_notes.models import Decision"), note
    main = "def main():\n    pass\n"  # each command has its own
    agent.write_all({"meeting_notes/__main__.py": main})
    assert agent.twin_function({"meeting_notes/selfcheck.py": main}, {"meeting_notes/selfcheck.py": None}) == ""


def test_a_function_that_another_file_imports_moves_out_of_the_function_it_stands_in(repo):
    """is_unclear stood inside filter_decisions in all seven answers, and pipeline.py imports it."""
    agent.write_all({"meeting_notes/pipeline.py": "from meeting_notes.calc import keep, is_unclear\n"})
    nested = ("def keep(items):\n    \"\"\"Keep some.\"\"\"\n\n    def is_unclear(item):\n        text = item.strip()\n        return not text\n\n"
              "    return [item for item in items if is_unclear(item)]\n")
    fixed = agent.repaired("meeting_notes/calc.py", None, nested)
    assert fixed.startswith("def is_unclear(item):\n    text = item.strip()\n    return not text\n\n\ndef keep(items):\n"), fixed
    assert fixed.count("def is_unclear") == 1 and agent.repaired("meeting_notes/calc.py", None, fixed) == fixed
    for stays in (nested.replace("not text", "text in items"), nested.replace("is_unclear", "is_short")):  # needs items; nobody imports it
        assert agent.repaired("meeting_notes/calc.py", None, stays) == stays


def test_a_line_repeated_beside_a_change_goes_back_to_the_model():
    """The answer added a line above 'kept = clean(notes)' and wrote that line again. A later task then found two places for its change."""
    old = "def f(notes):\n    kept = clean(notes)\n    return kept\n"
    new = old.replace("    kept", "    notes = copy(notes)\n    kept = clean(notes)\n    kept", 1)
    note = agent.doubled_line({"meeting_notes/pipeline.py": new}, {"meeting_notes/pipeline.py": old})
    assert "twice" in note and note.endswith("Write it only once: kept = clean(notes)"), note
    assert agent.doubled_line({"app.py": new}, {"app.py": None}) and agent.doubled_line({"app.py": old}, {"app.py": None}) == ""
    assert agent.doubled_line({"app.py": new}, {"app.py": new}) == "" and agent.doubled_line({"tests/test_a.py": new, "docs/a.md": new}, {}) == ""
    assert agent.doubled_line({"app.py": "x = [\n    [\n        1,\n        1,\n    ],\n]\n"}, {}) == ""  # short lines may repeat
    twice = "from meeting_notes.quotes import find\n" * 2 + "\n\ndef f(notes):\n    return find(notes)\n"  # an import goes without a new attempt
    assert agent.doubled_line({"app.py": twice}, {}) == "" and agent.repaired("app.py", None, twice).count("import find") == 1


def test_a_copy_inside_another_function_shows_the_original_again():
    """The first answer put a whole second add_missing() into find(); the next one made the right change and left the copy there."""
    old = "def find(t):\n    return t\n\n\ndef add_missing(notes):\n    return notes\n"
    new = old.replace("    return t\n", "    def add_missing(notes):\n        return notes + [t]\n\n    return t\n")
    path, note = agent.misplaced_copy({"tests/test_a.py": new, "meeting_notes/commitments.py": new}, {"meeting_notes/commitments.py": old})
    assert path == "meeting_notes/commitments.py" and "a second time, inside the function find" in note, note
    helper = old.replace("    return t\n", "    def key(x):\n        return x\n\n    return key(t)\n")
    for fine, base in ((old, None), (helper, old), (new, new)):  # a helper of its own, or a copy that was there before
        assert agent.misplaced_copy({"meeting_notes/commitments.py": fine}, {"meeting_notes/commitments.py": base}) is None


def test_a_whole_function_given_for_its_first_line_does_not_stay_twice():
    old = ("import st\n\n\ndef show(notes):\n    \"\"\"Show.\"\"\"\n    st.title('Notes')\n    for n in notes:\n        st.write(n)\n"
           "    st.divider()\n\n\ndef label(n):\n    if n == 1:\n        return 'one'\n    return str(n)\n")
    edit = lambda find, put: agent.merge("meeting_notes/a.py", old, f"<<<<<<< SEARCH\n{find}\n=======\n{put}\n>>>>>>> REPLACE")  # noqa: E731
    body = "    \"\"\"Show.\"\"\"\n    st.title('Notes')\n    st.caption(label(len(notes)))\n    for n in notes:\n        st.write(n)\n    st.divider()"
    want = old.replace("    for n in notes", "    st.caption(label(len(notes)))\n    for n in notes")
    assert edit("def show(notes):", "def show(notes):\n" + body) == (want, "")  # its first line named, all of it written
    whole = want.rstrip()
    assert edit("import st\n\n\ndef show(notes):", whole) == (want, "")  # the top of the file named, all of it written
    assert edit("    st.title('Notes')", "def show(notes):\n" + body) == (want, "")  # a line in the middle
    # A new function that looks like its neighbour takes nothing away.
    twin = "def label2(n):\n    if n == 1:\n        return 'one'\n    return str(n)"
    assert edit("    st.divider()", "    st.divider()\n\n\n" + twin) == (old.replace("    st.divider()\n", f"    st.divider()\n\n\n{twin}\n"), "")
    assert edit("def label(n):", twin + "\n\n\ndef label(n):") == (old.replace("def label(n):", twin + "\n\n\ndef label(n):"), "")


def test_a_function_repeated_in_another_place_replaces_its_old_version():
    old = "import st\n\n\ndef a():\n    return 1\n\n\ndef b():\n    return 2\n\n\n@st.keep\ndef c():\n    return a()\n"
    edit = lambda find, put, old=old: agent.merge("meeting_notes/a.py", old, f"<<<<<<< SEARCH\n{find}\n=======\n{put}\n>>>>>>> REPLACE")  # noqa: E731
    new_c = "@st.keep\ndef c():\n    return a() + 1"
    # The old c stands below: Python would use that one and ignore the change.
    text, note = edit("def a():\n    return 1", "def a():\n    return 1\n\n\n" + new_c)
    assert text == f"import st\n\n\ndef a():\n    return 1\n\n\n{new_c}\n\n\ndef b():\n    return 2\n" and note == ""
    # An unchanged copy above or below the changed one is not the version that counts.
    text, _ = edit("    return a()", "    return a() + 1\n\n\ndef a():\n    return 1")
    assert text.count("def a():") == 1 and text.count("def c():") == 1 and "return a() + 1" in text
    # What was doubled before the change stays as Python reads it: the last one counts.
    twice = "def a():\n    return 1\n\n\ndef a():\n    return 2\n\n\ndef b():\n    return 3\n"
    assert "return 2" in edit("    return 3", "    return 4", twice)[0]


def test_an_import_the_file_still_needs_comes_back():
    old = ("import json\nimport os\nfrom pydantic import BaseModel\n\n\nclass A(BaseModel):\n    a: int\n\n\n"
           "def load(s):\n    return json.loads(s)\n")
    edit = lambda find, put: agent.merge("meeting_notes/a.py", old, f"<<<<<<< SEARCH\n{find}\n=======\n{put}\n>>>>>>> REPLACE")[0]  # noqa: E731
    new_class = "class B(BaseModel):\n    b: int\n\n\nclass A(BaseModel):"
    text = edit(old[:old.index("    a: int")].rstrip(), new_class)  # the imports were named, but not written again
    assert text.startswith("import json\nfrom pydantic import BaseModel\n") and new_class in text
    assert edit("import json\nimport os", "import json") == old.replace("import os\n", "")  # what nothing uses may go
    page = "import os\nfrom shop.basket import add, pay\n\nadd()\npay()\n"  # the lost name goes back into its line, no second import
    assert agent.with_needed_imports(page, page.replace("add, pay", "add")) == page
    moved = "from shop.basket import add\n\ndef pay():\n    add()\n\npay()\n"  # the file has its own pay() now
    assert agent.with_needed_imports(page, moved) == moved


def test_the_code_list_names_every_module_but_details_only_the_ones_a_task_mentions(repo):
    make_commit(repo, "meeting_notes/render.py", "SIZE = 3\n\n\ndef count_label(n: int) -> str:\n    return str(n)\n", "a")
    make_commit(repo, "meeting_notes/zones.py", "class Zone:\n    name: str\n\n\ndef find_zone(name):\n    return Zone()\n", "b")
    make_commit(repo, "tests/test_zones.py", "def test_x():\n    pass\n", "c")
    make_commit(repo, "app.py", "def page():\n    pass\n", "d")
    task = {"id": "T1", "files": ["meeting_notes/ui_results.py"], "context": [], "hint": "Use count_label from meeting_notes.render."}
    assert agent.api_map(task) == ("meeting_notes/render.py\n  SIZE = 3\n  def count_label(n: int) -> str\n"
                                   "meeting_notes/zones.py: Zone, find_zone\napp.py: page")
    task["context"] = ["app.py"]  # a file the model reads counts too
    make_commit(repo, "app.py", "from meeting_notes.zones import find_zone\n\n\ndef page():\n    pass\n", "e")
    assert "  def find_zone(name)" in agent.api_map(task) and "app.py\n  def page()" in agent.api_map(task)
    assert agent.project_listing().splitlines() == ["app.py", "meeting_notes/render.py", "meeting_notes/zones.py"]
