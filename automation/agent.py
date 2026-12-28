"""Develop backlog tasks with a local Ollama model, one tested commit per task.

Runs in the read-only workflow job: there are no repository credentials here.
The model sees only the files a task lists. Checks and tests run with a
minimal environment, so nothing secret can reach model-written code.
"""
import argparse
import ast
import builtins
import datetime as dt
import difflib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
import typing
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import takewhile
from pathlib import Path

import ops

ROOT = ops.ROOT
OLLAMA = "http://127.0.0.1:11434"
PY = sys.executable
# A test whose loop fills a list without end would take the whole runner down; here it ends as a MemoryError.
LIMIT = ["prlimit", "--data=4294967296"] if shutil.which("prlimit") else []  # Linux only
MAX_ATTEMPTS = 4
ALREADY_PASSES = "acceptance check already passes before any change"
REAL_MODEL_ATTEMPTS = 2  # a check that runs the real model can take many minutes per attempt on a CPU
# Different runs explore different answers; within a run each retry also changes seed and temperature.
SEED_BASE = int(os.environ.get("SEED_BASE", "0") or 0)
ENV = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME", "USERPROFILE", "HOMEDRIVE", "HOMEPATH", "APPDATA",
                                                    "LOCALAPPDATA", "LANG", "SYSTEMROOT", "TEMP", "TMP", "OLLAMA_MODEL")}
ENV.update(PYTHONPATH=str(ROOT), PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1", OLLAMA_HOST="127.0.0.1:11434")

SYSTEM = """You are a careful Python developer on "Meeting Notes AI", a Streamlit app that turns a pasted
meeting transcript into a summary, confirmed decisions, action items and open questions, using a
locally installed Ollama model. Python 3.12. Libraries available: the standard library, streamlit,
pydantic (v2), requests, pytest. Nothing else.

Rules:
- The acceptance check is the specification and cannot change. Make every assertion in it pass
  exactly as written: same function names, arguments, return values, spelling and letter case.
- Write only the files listed under "Files you may write". Write new and short files in full. Never
  repeat a long file: send only its changed parts, in the form described at the end of the task.
- Keep existing behaviour and existing public functions unless the task says otherwise.
- Every file imports everything it uses at the top; a file that calls st.something starts with
  `import streamlit as st`.
- Prefer plain functions and the standard library. Use Pydantic only for data models, and then
  only the v2 API (field_validator, model_validator, model_dump), never v1 `validator`.
- Tests use pytest, are deterministic and never call a real model or the network (use fakes).
- In tests write non-ASCII text directly (for example 'María') or with a single backslash escape;
  never put two backslashes before a "u" escape, which turns it into plain text.
- Tests never change module-level data such as dicts or lists in the code under test; build their own
  copies or use monkeypatch, so one test cannot break another.
- Later tasks add more samples, fields, buttons and columns. Test that your part is there, never how many
  there are in total or that there is nothing else.
- Be brief: at most 3 focused test functions per test file, no explanations outside the FILE blocks,
  and comments only where the code cannot speak for itself. Shorter answers finish faster on a CPU.
- App tests use streamlit.testing.v1.AppTest.from_file with the absolute path of app.py and set the
  environment variable MEETING_NOTES_FAKE_MODEL=1 (monkeypatch.setenv) so no real model is called.
- AppTest.from_function(page) runs only the text of page itself, not the test around it: put every
  import and all the data page needs inside page (no outer variables or closures).
- Use only fictional people and meetings. Never log or print transcript text.
- Reply with one block per file, exactly like this, and nothing else:

FILE: path/to/file.py
```python
<entire file content, or only the changed parts of a long file>
```
"""


def run(cmd, timeout=900):
    try:
        p = subprocess.run([*LIMIT, *cmd], cwd=ROOT, env=ENV, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=timeout)
        return p.returncode, (p.stdout + p.stderr).strip()  # whole: summarize() picks the lines; a cut tail loses the error
    except subprocess.TimeoutExpired:
        return 124, f"timed out after {timeout}s: something never ends, for example a loop or a replaced function in your test that calls itself"


def pytest(*paths):
    return run([PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", *paths])


# A check may look at one widget while the rest of the page has crashed, so every run of the page is checked.
PAGE_ERRORS_FAIL = '''import pytest
from streamlit.testing.v1 import AppTest


@pytest.fixture(autouse=True)
def page_must_not_crash(monkeypatch):
    run = AppTest._run

    def checked(self, *args, **kwargs):
        page = run(self, *args, **kwargs)
        errors = [e.message for e in page.exception]
        assert not errors, f"the page shows an error: {errors}"
        return page

    monkeypatch.setattr(AppTest, "_run", checked)
'''


def acceptance(task):
    """Run the task's check as a pytest test so failures show the actual values, not a bare AssertionError."""
    with tempfile.TemporaryDirectory() as tmp:
        if "AppTest" in task["check"]:
            (Path(tmp) / "conftest.py").write_text(PAGE_ERRORS_FAIL, encoding="utf-8")
        test = Path(tmp) / "test_acceptance.py"
        test.write_text("def test_acceptance():\n" + textwrap.indent(textwrap.dedent(task["check"]).strip(), "    ") + "\n",
                        encoding="utf-8")
        (Path(tmp) / "pytest.ini").write_text("[pytest]\nverbosity_assertions = 2\n", encoding="utf-8")  # whole values, never 'Draft the a...the room'
        return run([PY, "-m", "pytest", "-q", "-vv", "--tb=long", "-p", "no:cacheprovider", "-c", str(Path(tmp) / "pytest.ini"),
                    "--rootdir", tmp, str(test)],
                   timeout=3700 if "OLLAMA_MODEL" in task["check"] else 600)  # a real model needs minutes per case on a CPU


_capabilities = {}


def capabilities(model):
    if model not in _capabilities:
        req = urllib.request.Request(f"{OLLAMA}/api/show", json.dumps({"model": model}).encode(),
                                     {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=60) as r:
            _capabilities[model] = json.load(r).get("capabilities", [])
    return _capabilities[model]


MAX_NEW_TESTS = 4  # the prompt asks for at most 3; 2% of the simulated answers wrote tests until num_predict
TEST_FILE = re.compile(r"^[#*>\s]*FILE:\s*[`*]*(tests/[\w./-]+?)[`*]*\s*$", re.M)
TEST_START = re.compile(r"^(?:@.*\n(?:[ \t)\]].*\n)*)*def test_", re.M)  # with its decorators


def without_runaway(text):
    """The answer cut where it runs away: after the first copy of lines it writes over and over, or before the first test
    too many in its last file. None while it does neither."""
    lines = text[:text.rfind("\n") + 1].splitlines()  # the last line may still grow
    for size in range(1, 13):  # 1 of 410 recorded answers repeated three lines until num_predict
        if len(lines) >= 8 * size and lines[-8 * size:] == lines[-size:] * 8:
            return "\n".join(lines[:-7 * size]).rstrip() + "\n```\n"
    header = next(reversed([*TEST_FILE.finditer(text)]), None)
    if not header:
        return None
    starts = [m.start() for m in TEST_START.finditer(text, header.end())]
    allowed = len(TEST_START.findall(read(header[1]) or "")) + MAX_NEW_TESTS  # tests the file already has are kept
    return text[:starts[allowed]].rstrip() + "\n```\n" if len(starts) > allowed else None


def chat(model, prompt, attempt=1, timeout=3600):  # the longest wait for one piece; a long prompt takes minutes
    # A new seed and more temperature on each retry, otherwise the model repeats the same wrong answer.
    body = {"model": model, "stream": True, "keep_alive": "60m",
            "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}],
            # 0.8 lost the reply format in 4 of 68 simulated attempts without solving more than 0.6 did
            "options": {"temperature": (0.2, 0.4, 0.5, 0.6)[min(attempt, 4) - 1], "num_ctx": 16384,
                        "num_predict": 6144, "seed": SEED_BASE * 10 + attempt}}
    if "thinking" in capabilities(model):
        body["think"] = False  # reasoning tokens are too slow on a CPU runner
    req = urllib.request.Request(f"{OLLAMA}/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    text, pieces, start = "", 0, None
    with urllib.request.urlopen(req, timeout=timeout) as r:  # leaving the block early makes Ollama stop writing
        for line in r:
            data = json.loads(line)
            if "error" in data:
                raise RuntimeError(data["error"])
            piece = data["message"]["content"]
            text, pieces, start = text + piece, pieces + 1, start or time.time()
            if data.get("done"):
                return text, data
            if "\n" in piece and (cut := without_runaway(text)):
                return cut, {"eval_count": pieces, "eval_duration": int((time.time() - start) * 1e9)}
    raise RuntimeError("the model's answer broke off")


def parse_files(text, partial=()):
    """FILE: path headers, each followed by a fenced block; the last fence closes it (allows nested fences).
    Several blocks with changed parts of one file belong together; of a complete file the last block counts."""
    files = {}
    parts = re.split(r"^[#*>\s]*FILE:\s*[`*]*([\w./-]+?)[`*]*\s*$", text, flags=re.M)
    for path, chunk in zip(parts[1::2], parts[2::2]):
        lines = chunk.splitlines()
        fences = [i for i, line in enumerate(lines) if line.strip().startswith("```")]
        if len(fences) == 1 and EDIT.search(chunk):  # changed places are complete without the last fence
            fences.append(len(lines))
        if len(fences) >= 2:
            body = "\n".join(lines[fences[0] + 1:fences[-1]]).rstrip() + "\n"
            more = path in files and path in partial and (path != "app.py" or EDIT.search(body))
            files[path] = files[path] + "\n\n" + body if more else body
    return files


def start(n):
    """The first line of a definition, with its decorators."""
    return min([n.lineno, *(d.lineno for d in getattr(n, "decorator_list", []))])


def defined(n):
    """The name that a statement defines, or None."""
    target = n.targets[0] if isinstance(n, ast.Assign) else n.target if isinstance(n, ast.AnnAssign) else n
    return getattr(target, "id", None) or getattr(target, "name", None)


def splice(old, new):
    """old with the functions, classes, constants and imports of new put in; everything else in old stays."""
    try:
        before, after = ast.parse(old).body, ast.parse(new).body
    except SyntaxError:
        return new  # the acceptance check reports it

    lines, source = old.splitlines(), new.splitlines()
    place = {defined(n): n for n in before if defined(n)}
    top = next((n.end_lineno for n in before if isinstance(n, (ast.Import, ast.ImportFrom))),
               before[0].end_lineno if ast.get_docstring(ast.parse(old)) else 0)
    main = next((n.lineno for n in before if isinstance(n, ast.If) and "__name__" in ast.unparse(n.test)), None)
    edits, imports, added = [], [], []
    for n in {defined(n) or i: n for i, n in enumerate(after)}.values():  # of two versions the last one counts
        text = source[start(n) - 1:n.end_lineno]
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            imports += [] if text[0] in lines else text
        elif defined(n) in place:
            edits.append((start(place[defined(n)]), place[defined(n)].end_lineno, text))
        elif defined(n):
            added += [*text, "", ""] if main else ["", "", *text]
    end = main or len(lines) + 1
    for first, last, text in sorted([*edits, (top + 1, top, imports), (end, end - 1, added)], reverse=True):
        lines[first - 1:last] = text
    return "\n".join(lines).rstrip() + "\n"


EDIT = re.compile(r"^<{5,9} ?SEARCH.*\n((?:.*\n)*?)={5,9} *\n((?:.*\n)*?)>{5,9}.*\n?", re.M)  # any word may follow the end


def repeated(rest, text):
    """How many of the lines next to a SEARCH place its new text holds too. A small model often names only the first
    line of a function and then writes all of it: without this, the old body would stay as a second copy."""
    same = {i for m in difflib.SequenceMatcher(None, rest, text, False).get_matching_blocks() for i in range(m.a, m.a + m.size)}
    size = found = 0
    for i, line in enumerate(rest):
        found += i in same
        if i not in same and re.match(r"(def|class) ", line):
            break  # never drop a function that the answer does not contain
        if i in same and found >= max(2, 0.7 * (i + 1)):
            size = i + 1
    return size


def indent(line):
    return len(line) - len(line.lstrip())


def place(lines, find, text, near=False):
    """Where the SEARCH lines stand: (index of the first, of the last, new lines for them), or None if not exactly once.
    near: one line in five may differ, because a small model writes a comment from memory. The file keeps its own line."""
    code = [i for i, line in enumerate(lines) if line.strip()]  # empty lines do not have to match
    runs = [code[k:k + len(find)] for k in range(len(code) - len(find) + 1) if find]
    exact = [r for r in runs if [lines[i].rstrip() for i in r] == find]
    places = exact or [r for r in runs if [lines[i].strip() for i in r] == [line.strip() for line in find]]
    if near and not places and len(find) > 4:
        fits = [sum(lines[i].strip() == line.strip() for i, line in zip(r, find)) for r in runs]
        places = [r for r, fit in zip(runs, fits) if fit == max(fits) >= 0.8 * len(find)]
    if len(places) != 1:
        return None
    if not exact:
        # A small model often gets the indentation of the copied lines wrong. Unchanged lines keep their own, and
        # new lines move with them until one stands further left, where that block ends.
        own, given = {line: lines[i] for i, line in zip(places[0], find)}, text
        base, shift, text = indent(find[0]), indent(lines[places[0][0]]) - indent(find[0]), []
        for line in given:
            if line in own:
                text.append(own[line])
                base, shift = indent(line), indent(own[line]) - indent(line)
                continue
            if line and indent(line) < base:
                base = shift = 0
            text.append((" " * max(indent(line) + shift, 0) + line.strip()).rstrip())
    plain, given = [[line.strip() for line in part if line.strip()] for part in ([lines[i] for i in places[0]], text)]
    kept = [m for m in difflib.SequenceMatcher(None, plain, given, False).get_matching_blocks() if m.size]
    head, tail = (kept[0].b, kept[-1].b + kept[-1].size) if kept else (len(given), 0)
    first, last = code.index(places[0][0]), code.index(places[0][-1])
    around = [lines[i].strip() for i in code]
    above = repeated(around[:first][::-1], given[:head][::-1])
    while above and indent(lines[code[first - above]]) > indent(lines[places[0][0]]):
        above -= 1  # never the rest of a function whose first line stays
    first -= above
    last += repeated(around[last + 1:], given[tail:])
    return code[first], code[last], text


def without_old_versions(old, text):
    """A small model often writes functions again that also stand elsewhere in the file. Its version is the one that
    counts, also when the old one stands further down, where Python would use that one."""
    defs = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
    try:
        before = {(n.name, ast.unparse(n)) for n in ast.parse(old).body if isinstance(n, defs)}
        after = [n for n in ast.parse(text).body if isinstance(n, defs)]
    except SyntaxError:
        return text  # the acceptance check reports it
    versions, lines = {}, text.splitlines()
    for n in after:
        versions.setdefault(n.name, []).append(n)
    counts = {([n for n in same if (n.name, ast.unparse(n)) not in before] or same)[-1] for same in versions.values()}
    for n in reversed([n for n in after if n not in counts]):
        end = n.end_lineno
        while end < len(lines) and not lines[end].strip():
            end += 1
        del lines[start(n) - 1:end]
    return "\n".join(lines).rstrip() + "\n"


def with_needed_imports(old, text):
    """An import that a change swept away comes back while the file still uses one of its names."""
    try:
        before, after = ast.parse(old).body, ast.parse(text)
    except SyntaxError:
        return text  # the acceptance check reports it
    imports = (ast.Import, ast.ImportFrom)
    names = lambda n: {(a.asname or a.name).split(".")[0] for a in n.names}  # noqa: E731
    have = {name for n in ast.walk(after) for name in (names(n) if isinstance(n, imports) else [getattr(n, "name", "")])}
    used = {n.id for n in ast.walk(after) if isinstance(n, ast.Name)} - have
    lost = next((n for n in before if isinstance(n, imports) and names(n) & used), None)
    if not lost:
        return text
    same = next((n for n in after.body if isinstance(n, ast.ImportFrom) and n.module == getattr(lost, "module", "")), None)
    if same:  # its names go back into the changed line; a second import of the same module would be untidy
        lost.names = same.names + [a for a in lost.names if (a.asname or a.name) in used]
        lines = text.splitlines()
        lines[same.lineno - 1:same.end_lineno] = [ast.unparse(lost)]
        fixed = "\n".join(lines) + "\n"
    else:
        fixed = splice(text, ast.unparse(lost))
    return with_needed_imports(old, fixed) if fixed != text else text


def nearest(lines, find):
    """The lines of the file that are most like SEARCH lines it does not have, with a heading, or ''."""
    code = [line for line in lines if line.strip()]
    runs = ["\n".join(code[k:k + len(find)]) for k in range(len(code) - len(find) + 1)]
    near = difflib.get_close_matches("\n".join(find), runs, 1, 0.6)
    return f"\nThe nearest lines in the file are:\n{near[0]}" if near and "\n".join(find) not in runs else ""


def in_real_line(real, find, put):
    """The change from find to put, made in the line as it really is, or None when both concern the same words."""
    line, new, own = (re.findall(r"\w+|\s+|.", part) for part in (find, put, real))
    edits, slips_ = ([(a, b, other[c:d]) for tag, a, b, c, d in difflib.SequenceMatcher(None, line, other, False).get_opcodes()
                      if tag != "equal"] for other in (new, own))
    if any(a <= d and c <= b for a, b, _ in edits for c, d, _ in slips_):
        return None
    for a, b, words in sorted(edits + slips_, reverse=True):
        line[a:b] = words
    return "".join(line)


def place_with_slip(lines, find, text):
    """place() for lines the model copied with a slip, such as text = st.text_area(...) where the file has only
    st.text_area(...). Told so, it repeated the slip. Only for changes inside lines, and if one place is meant."""
    code = [i for i, line in enumerate(lines) if line.strip()]
    if not find or len(find) != len(text) or len(code) < len(find):
        return None
    like = lambda run: difflib.SequenceMatcher(None, "\n".join(lines[i].strip() for i in run),  # noqa: E731
                                               "\n".join(line.strip() for line in find), False).ratio()
    runs = sorted(((like(run), run) for k in range(len(code) - len(find) + 1) for run in [code[k:k + len(find)]]), reverse=True)
    (best, run), second = runs[0], runs[1][0] if len(runs) > 1 else 0
    changed = [in_real_line(lines[i], a, b) for i, a, b in zip(run, find, text)]
    return (run[0], run[-1], changed) if best >= 0.85 and best - second >= 0.05 and None not in changed else None


def whole_functions(lines, find, text):
    """The complete functions that a change adds next to its SEARCH lines, or ''. Also those that it puts in place of
    lines only the model knows, such as an empty version of its own function, if the file does not have them yet."""
    size, code = len(find), [i for i, line in enumerate(text) if line.strip()]
    known = set(re.findall(r"^(?:def|class) (\w+)", "\n".join(lines), re.M))
    parts = [(code[:size], text[code[size]:]), (code[-size:], text[:code[-size]])] if size < len(code) else []
    for copied, rest in [*parts, ([], text)]:
        try:
            nodes = ast.parse("\n".join(rest)).body
        except SyntaxError:
            continue
        names = {n.name for n in nodes if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
        fits = [text[i].strip() for i in copied] == [line.strip() for line in find] if copied else not names & known
        if fits and nodes and len(names) == len(nodes):
            return "\n".join(rest).rstrip()
    return ""


def merge(path, old, new):
    """(old with the changed parts of new put in, a note for the model about parts that could not be used)."""
    if not EDIT.search(new):
        if path == "app.py":  # a script has no functions to replace: without marked places it came whole
            return new, ""
        try:
            ast.parse(new)
        except SyntaxError as e:
            return old, (f"\nThe block for {path} is not complete Python code ({e.msg}, line {e.lineno} of the block), so it was "
                         "not used. Send every changed function whole, from its def line to its last line.")
        return splice(old, new), ""
    original, missed, loose = old.splitlines(), [], []
    lines, spans = list(original), [(i, i) for i in range(len(original))]  # spans: the original lines each line stands for
    starts = {find.strip().splitlines()[0].strip() for find, _ in EDIT.findall(new) if find.strip()}
    for find, put in EDIT.findall(new):
        find, text = ([line.rstrip() for line in part.rstrip().splitlines()] for part in (find, put))
        find = [line for line in find if line]
        found = place(lines, find, text)
        if not found and (found := place(original, find, text)):
            # Two changes of one place, both based on the original: the later one counts if it covers the earlier one.
            a, b, new_lines = found
            at = [i for i, (x, y) in enumerate(spans) if x <= b and a <= y]
            found = (at[0], at[-1], new_lines) if at and all(a <= spans[i][0] and spans[i][1] <= b for i in at) else None
        if not found:
            if place(lines, [line for line in text if line], []):  # the change is already there
                continue
            if not (found := place(lines, find, text, near=True) or place_with_slip(lines, find, text)):
                whole = whole_functions(lines, find, text) if find and path != "app.py" else ""
                (loose if whole else missed).append(whole or "\n".join(find) + nearest(lines, find))
                continue
        first, last, text = found
        below = next((line for line in lines[last + 1:] if line.strip()), "")
        if (len(text) > 1 and re.match(r"\s*(?:async )?(?:def|class) .*:$", text[-1]) and indent(below) <= indent(text[-1])
                and text[-1].strip() != lines[last].strip()):
            text = text[:-1]  # the header of a neighbour, copied as in the example below, but without its body
            while text and (not text[-1].strip() or text[-1].lstrip().startswith("@")):
                text.pop()
        move = indent(text[-1]) - indent(lines[last]) if text and text[-1].strip() == lines[last].strip() else 0
        if move and text[-1].endswith(":"):  # a line that opens a block takes its block along
            block = [i for i in range(last + 1, len(lines)) if lines[i].strip()]
            block = list(takewhile(lambda i: indent(lines[i]) > indent(lines[last]), block))
            if block and lines[block[0]].strip() not in starts:  # otherwise the model moves the block itself
                for i in block:
                    lines[i] = " " * (indent(lines[i]) + move) + lines[i].strip()
        span = (min(x for x, _ in spans[first:last + 1]), max(y for _, y in spans[first:last + 1]))
        lines[first:last + 1], spans[first:last + 1] = text, [span] * len(text)
    note = (f"\nThese SEARCH lines are not in {path} exactly once, so that change was not made. Copy them exactly from the "
            "file above, with a neighbouring line if they occur twice:\n" + "\n---\n".join(missed)) if missed else ""
    text = "\n".join(lines).rstrip() + "\n"
    for whole in loose:  # a module finds a function wherever it stands, so an unclear place is no reason to lose it
        text = f"{text}\n\n{whole}" if syntax_error({path: text}) else splice(text, whole)
    return with_needed_imports(old, without_old_versions(old, text)), note


PLACES = """How to answer for {0}: it is a long file, so never repeat it. Its block holds only the changed places in this form.
The lines under SEARCH are copied exactly from the file above, only the ones you change and one next to a new line; the
lines under ======= take their place. Everything else stays as it is, so do not repeat it. To delete
lines, leave the part under ======= empty. Example with a new import, one changed
line and one new function:

FILE: {0}
```python
<<<<<<< SEARCH
from shop.prices import price_of
=======
from shop.prices import price_of
from shop.shipping import shipping_for
>>>>>>> REPLACE

<<<<<<< SEARCH
    total = price
=======
    total = price + shipping_for(order)
>>>>>>> REPLACE

<<<<<<< SEARCH
def next_function(order):
=======
def new_function(order):
    return order.name


def next_function(order):
>>>>>>> REPLACE
```"""


def in_parts(path, text):
    """Long existing code: rewriting it whole is slow on a CPU, and small models lose or double lines. Modules below
    100 lines do better with the whole file (tried side by side). In app.py, one long script, whole answers kept
    dropping lines that had nothing to do with the task, so there changed places are asked for much earlier."""
    least = 30 if path == "app.py" else 100
    return bool(text) and text.count("\n") >= least and bool(re.match(r"(app|(meeting_notes|evaluation)/\w+)\.py$", path))


def read(path):
    p = ROOT / path
    return p.read_text(encoding="utf-8") if p.exists() else None


def write_all(files):
    for path, content in files.items():
        p = ROOT / path
        if content is None:
            p.unlink(missing_ok=True)
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8", newline="\n")


def project_listing():
    names = ops.git("ls-files", "meeting_notes", "tests", "docs", "evaluation", "app.py").splitlines()
    # over 200 test names would take a slow runner a minute to read and tell the model nothing
    return "\n".join(n for n in names if not n.startswith("tests/test_")) or "(no project files yet)"


IMPORTS = {"st": "import streamlit as st", "pytest": "import pytest", "AppTest": "from streamlit.testing.v1 import AppTest",
           "Path": "from pathlib import Path", "BaseModel": "from pydantic import BaseModel", "meeting_notes": "import meeting_notes"}


def homes(name):
    """The project's modules that define a name."""
    return [f"meeting_notes.{p.stem}" for p in sorted((ROOT / "meeting_notes").glob("*.py"))
            if re.search(rf"^(?:def|class) {name}\b|^{name}\s*[:=]", p.read_text(encoding="utf-8"), re.M)]


def import_line(name):
    """The line that imports a name from the project, the libraries it uses or the standard library, or ''."""
    if name in IMPORTS:
        return IMPORTS[name]
    if found := homes(name):
        return f"from {found[0]} import {name}"
    return f"import {name}" if name in sys.stdlib_module_names else f"from typing import {name}" if name in typing.__all__ else ""


def taken_from(path):
    """The names that other files of the project import from this one."""
    code = "\n".join(p.read_text(encoding="utf-8") for d in ("", "meeting_notes", "evaluation", "tests") for p in (ROOT / d).glob("*.py"))
    module = re.escape(path[:-3].replace("/", "."))
    return set(re.findall(r"\w+", " ".join(re.findall(rf"^\s*from {module} import (\([^)]*\)|.*)", code, re.M))))


def with_functions_outside(path, text):
    """A function that another file imports goes directly above the function it stands in: a small model put it there in
    every attempt, also after it was told. One that uses values of the outer function stays."""
    try:
        body = ast.parse(text).body
    except (SyntaxError, ValueError):
        return text
    bound = lambda nodes: {getattr(n, "asname", None) or getattr(n, "name", None) or getattr(n, "id", None) or n.arg for n in nodes  # noqa: E731
                           if isinstance(n, (ast.arg, ast.alias, ast.FunctionDef)) or isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load)}
    wanted = taken_from(path) - {defined(n) for n in body}
    for outer in body:
        for f in outer.body if isinstance(outer, ast.FunctionDef) else ():
            own = set(ast.walk(f))
            if isinstance(f, ast.FunctionDef) and f.name in wanted and not (
                    {n.id for n in own if isinstance(n, ast.Name)} - bound(own)) & bound(set(ast.walk(outer)) - own - {outer}):
                lines = text.splitlines()
                moved = [line[f.col_offset:] for line in lines[start(f) - 1:f.end_lineno]]
                del lines[start(f) - 1:f.end_lineno]
                lines[start(outer) - 1:start(outer) - 1] = [*moved, "", ""]
                return with_functions_outside(path, "\n".join(lines) + "\n")
    return text


def with_needed_names(path, old, text):
    """A function or constant that the answer left out comes back while another file imports it: no task deletes one, but
    a small model puts a new function in place of an old one, and did so again after it was told."""
    try:
        was, now = ({defined(n): n for n in ast.parse(code).body if defined(n)} for code in (old or "", text))
    except (SyntaxError, ValueError):
        return text
    if lost := was.keys() - now.keys():
        wanted = taken_from(path)
        for n in [was[key] for key in was if key in lost & wanted]:
            text = splice(text, "\n".join(old.splitlines()[start(n) - 1:n.end_lineno]))
    return text


def with_missing_imports(text):
    """A name the file uses but never defines gets its import if only one line can be meant: small models often forget
    that line, and a whole further attempt would go into it."""
    try:
        nodes = list(ast.walk(ast.parse(text)))
    except (SyntaxError, ValueError):
        return text
    known, imports, served = {*dir(builtins), "__file__"}, (ast.Import, ast.ImportFrom), set()
    names = lambda n: {(a.asname or a.name).split(".")[0] for a in n.names}  # noqa: E731
    for f in nodes:  # an import inside a function serves only this function
        if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)):
            own = [n for n in ast.walk(f) if isinstance(n, imports)]
            served |= {*own, *(a for i in own for a in i.names),
                       *(n for n in ast.walk(f) if isinstance(n, ast.Name) and any(n.id in names(i) for i in own))}
    for n in nodes:
        if n in served:
            continue
        if isinstance(n, imports):
            known |= names(n)
        elif not isinstance(n, ast.Name):  # functions, classes, parameters, except ... as
            known |= {getattr(n, "name", None), getattr(n, "arg", None)}
        elif not isinstance(n.ctx, ast.Load):
            known.add(n.id)
    used = dict.fromkeys(n.id for n in nodes if isinstance(n, ast.Name) and n.id not in known and n not in served)
    lines = [line for name in used if len(homes(name)) < 2 and (line := import_line(name))]
    return splice(text, "\n".join(lines)) if lines else text


def without_needless_imports(path, text):
    """Small models copy the imports of the check into the code. An import goes if the file never mentions its name or has it
    already; one from the app itself stays, because other modules may take it from here (nothing takes names from app.py)."""
    try:
        imports = [n for n in ast.parse(text).body if isinstance(n, (ast.Import, ast.ImportFrom))]
    except (SyntaxError, ValueError):
        return text
    lines, seen = text.splitlines(keepends=True), set()
    rest = lines.copy()
    for n in imports:
        rest[n.lineno - 1:n.end_lineno] = [""] * (n.end_lineno - n.lineno + 1)
    rest = "".join(rest)
    for n in imports:
        source, whole = getattr(n, "module", None) or "", "".join(lines[n.lineno - 1:n.end_lineno]).strip()
        keys = {(source, a.name, a.asname) for a in n.names}
        kept = source == "__future__" or source.startswith("meeting_notes") and path != "app.py"
        used = any(re.search(rf"\b{(a.asname or a.name).split('.')[0]}\b", rest) for a in n.names)
        if (keys <= seen or not kept and not used) and whole == ast.get_source_segment(text, n):
            lines[n.lineno - 1:n.end_lineno] = [""] * (n.end_lineno - n.lineno + 1)
        seen |= keys
    return "".join(lines)


def with_functions_first(text):
    """Functions and imports of a script go above the first line that needs them, directly or through another function: a
    small model writes them below it, and when told to move them it lost lines."""
    try:
        nodes = ast.parse(text).body
    except (SyntaxError, ValueError):
        return text
    places = {n.name: n for n in nodes if isinstance(n, ast.FunctionDef)}
    for n in nodes:
        for a in n.names if isinstance(n, (ast.Import, ast.ImportFrom)) else ():
            places.setdefault((a.asname or a.name).split(".")[0], n)
    for i, n in enumerate(nodes):
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            continue
        needed, todo = set(), [n]
        while todo:
            new = {x.id for x in ast.walk(todo.pop()) if isinstance(x, ast.Name)} & places.keys() - needed
            needed |= new
            todo += [places[f] for f in new]
        late = [f for f in nodes[i + 1:] if any(f is places[name] for name in needed)]
        if late:
            lines, at = text.splitlines(), start(n) - 1
            while at and lines[at - 1].startswith("#"):
                at -= 1  # a comment stays with its line
            moved = [line for f in late for line in ["", "", *lines[start(f) - 1:f.end_lineno]]] + ["", ""]
            for f in reversed(late):
                del lines[start(f) - 1:f.end_lineno]
            return with_functions_first(re.sub(r"\n{4,}", "\n\n\n", "\n".join(lines[:at] + moved + lines[at:])).strip() + "\n")
    return text


def repaired(path, old, text):
    """The file with those slips corrected that have only one right answer."""
    text = with_missing_imports(with_needed_names(path, old, with_functions_outside(path, text)))
    return without_needless_imports(path, with_functions_first(text))


def growing_loops():
    """The places where a loop adds to the very list it goes through."""
    places = []
    for path in ["app.py", *sorted(f"{d}/{f.name}" for d in ("meeting_notes", "evaluation", "tests") for f in (ROOT / d).glob("*.py"))]:
        for loop in ast.walk(ast.parse(read(path) or "")):
            if isinstance(loop, ast.For):
                places += [f"{path}, line {c.lineno}: {ast.unparse(c)}" for c in ast.walk(loop)
                           if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute)
                           and c.func.attr in ("append", "extend", "insert") and ast.unparse(c.func.value) == ast.unparse(loop.iter)]
    return places


def summarize(problem, limit=25):
    """The lines a small model needs: pytest's failing statement (>) and explanation (E), not the whole log."""
    problem, sep, ready_made = problem.partition("\nIf unsure, write ")  # a suggested test file is kept whole
    if sep:
        return summarize(problem, limit) + sep + ready_made
    lines = problem.splitlines()
    if any(re.match(r"E {9}[E>] ", line) for line in lines):  # the check runs pytest itself: that inner output counts
        lines = [lines[0], *(line[10:] for line in lines if line.startswith("E" + " " * 9))]
        problem = "\n".join(lines)
    # Streamlit AppTest dumps can hide the app's own error deep inside a huge repr; surface it first.
    found = re.findall(r'Exception\(message="([^"]{1,300})"', problem)
    # A crash during the app run is logged as "Uncaught app execution" + traceback; its last line is the error.
    for i, line in enumerate(lines):
        if line.endswith("Uncaught app execution"):
            rest = lines[i + 1:]
            end = next((j for j, n in enumerate(rest) if n and not n.startswith((" ", "Traceback"))), None)
            if end is None:
                continue
            # where it happened: the last traceback frame inside this project, with its code line
            frames = [(j, m) for j, n in enumerate(rest[:end])
                      if (m := re.match(r'\s+File "(.+)", line (\d+), in (\S+)', n)) and "site-packages" not in m[1]]
            where = ""
            if frames:
                j, m = frames[-1]
                code = rest[j + 1].strip() if j + 1 < end and not rest[j + 1].lstrip().startswith("File ") else ""
                path = m[1].replace(str(ROOT) + os.sep, "").replace(os.sep, "/")
                where = f" (in {path}, line {m[2]}, in {m[3]}{': ' + code if code else ''})"
            found.append(rest[end][:300] + where)
    app_errors = [f"The app raised: {m}" for m in dict.fromkeys(found)]
    key = [l[:400] for l in lines[1:] if l.startswith(("E ", ">", "FAILED", "ERROR"))]
    key += [l.strip()[:300] for l in lines if "SyntaxWarning" in l]  # e.g. "\u" in a bytes literal
    # Small models keep missing the same import or variable; name it outright.
    hints = []
    # from_function scripts run from a temporary file named by a 32-digit hash
    scripted = "is not defined" in problem and ("from_function" in problem or re.search(r"[/\\][0-9a-f]{32}\b", problem))
    missing = list(dict.fromkeys(re.findall(r"name '(\w+)' is not defined", problem)))
    where = re.search(r"((?:meeting_notes|evaluation|tests)[/\\]\w+\.py|app\.py):\d+: NameError", problem)
    where = where[1].replace("\\", "/") if where else ""
    for n in missing:
        page = read("app.py") or ""  # a script runs from top to bottom
        late = re.search(rf"^{n} = .+", page, re.M)
        if late:
            hints.append(f"Hint: app.py uses `{n}` before the line that sets it. Move this line up, above the place that uses it: {late[0]}")
        elif where or not scripted:
            hints.append(f"Hint: `{n}` is used but never defined or imported in {where or 'the file that uses it'}. "
                         + (f"Add this line at the top of that file: {line}" if (line := import_line(n))
                            else "Define it there, or import it at the top."))
    hints += [f"Hint: the exact text '{t}' must appear, with the same letter case and spacing."
              for t in dict.fromkeys(re.findall(r"^E\s+(?:AssertionError: )?assert \(?'([^'\n]{1,80})' in ", problem, flags=re.M))]
    for name, module in dict.fromkeys(re.findall(r"cannot import name '(\w+)' from '([\w.]+)'", problem)):
        path = module.replace(".", "/") + ".py"
        if homes(name):  # say where it really lives
            hints.append(f"Hint: import {name} from {homes(name)[0]}.")
        elif re.search(rf"^[ \t]+def {name}\b", read(path) or "", re.M):
            hints.append(f"Hint: {name} stands inside another function of {path}, so no other file can import it. Write it as "
                         "a function of its own, without indentation, above the function that uses it.")
    for kind, field in dict.fromkeys(re.findall(r"'(\w+)' object has no attribute '(\w+)'", problem)):
        text = next((read(home.replace(".", "/") + ".py") for home in homes(kind)), "")
        body = re.search(rf"^class {kind}\b.*\n((?:[ \t].*\n|\n)*)", text, re.M)
        if fields := re.findall(r"^    (\w+): ", body[1], re.M) if body else []:
            hints.append(f"Hint: {kind} has no '{field}'. It is an object with the fields {', '.join(fields)}; read them with a "
                         f"dot, as in x.{fields[0]}.")
    if scripted:
        hints.append("Hint: AppTest.from_function runs only the function's own text. Move the imports and data it "
                     "uses inside that function" + "".join(f": {line}" for n in missing[:1] if (line := import_line(n))) + ".")
    if "IndexError" in problem:  # an AppTest lookup such as [b for b in at.button if b.label == "X"][0] found nothing
        hints += [f"Hint: the app shows no {kind} labelled '{label}' at that point. If the app raised an error, fix that first. "
                  f"If the acceptance check asks for this label, add st.{kind}('{label}', ...) to the app code where the task "
                  "says; if only your own test does, use the exact label from the app code."
                  for kind, label in dict.fromkeys(re.findall(
                      r"^>.*at\.(\w+) if \w+\.label == [\"']([^\"']+)[\"']\]\[0\]", problem, flags=re.M))]
    if m := re.search(r"""^(?:E {9})?>.*\bat\.session_state\[['"](\w+)""", problem, re.M) if "has no key" in problem else None:
        hints.append(f"Hint: the page never stored '{m[1]}'. A test presses a button with .click() before .run(): button.click().run(timeout=60)")
    if "ElementList() is None" in problem:
        hints.append("Hint: at.exception, at.error and the like are lists and never None. Write: assert not at.exception")
    if re.search(r"attribute 'MonkeyPatch'|name 'monkeypatch' is not defined", problem):
        hints.append("Hint: monkeypatch comes from pytest by itself. Name it in the brackets of the test and create nothing: def test_journey(monkeypatch):")
    if "AppTest script run timed out" in problem:
        hints.append("Hint: the page never finishes. Either it calls st.rerun() in every run: compare first, and store and rerun only "
                     "if the new value differs from the stored one. Or a test waits for a real model: set MEETING_NOTES_FAKE_MODEL there.")
    if "IndexError: no such group" in problem:
        hints.append("Hint: group(1) is what a pair of brackets in the pattern found, and this pattern has no brackets. Write group() for the whole match.")
    if "MemoryError" in problem or "something never ends" in problem:
        hints.append("Hint: this loop never ends, because it adds to the very list it goes through. Change the entries in place, or "
                     "collect the results in a new list:\n" + "\n".join(places[:3]) if (places := growing_loops())
                     else "Hint: something never ends, for example a loop that adds to the list it goes through.")
    if re.search(r"There are multiple .{0,20}elements with the same", problem):  # Streamlit does not say where
        drawn = {}
        for path in ["app.py", *sorted(f"meeting_notes/{f.name}" for f in (ROOT / "meeting_notes").glob("*.py"))]:
            for n, line in enumerate((read(path) or "").splitlines(), 1):
                for call in re.findall(r"""st\.(?:sidebar\.)?(\w+)\(\s*(f?(?:'[^']*'|"[^"]*"))\s*[,)]""", line):
                    drawn.setdefault(call, []).append(f"{path}, line {n}: {line.strip()}")
        hints += ["Hint: these lines draw the same element twice. Keep one of them, and delete the other one together with the "
                  "lines that belong to it:\n" + "\n".join(places) for places in drawn.values() if len(places) > 1][:3]
    return "\n".join([lines[0], *app_errors, *(key or lines[1:])[:limit], *hints])


TASKS = {}  # every backlog task by ID, for dependency information; filled in main()


def objective(task):
    return task.get("objective") or task.get("why", "")


def behaviour(task):
    return task.get("behaviour") or task.get("deliverable", "")


def api_map(task):
    """What the project's code offers, so the model reuses real names instead of guessing them: signatures of the
    modules this task or its files mention, only the names of all others."""
    near = json.dumps([task] + [TASKS[n] for n in task.get("needs", []) if n in TASKS])
    near += "".join(read(p) or "" for p in task["files"] + task["context"])
    out = []
    paths = sorted((ROOT / "meeting_notes").glob("*.py")) + sorted((ROOT / "evaluation").glob("*.py")) + [ROOT / "app.py"]
    for path in paths:
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (OSError, SyntaxError, ValueError):
            continue
        lines = []
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and not node.name.startswith("_"):
                ret = f" -> {ast.unparse(node.returns)}" if node.returns else ""
                lines.append(f"  def {node.name}({ast.unparse(node.args)}){ret}")
            elif isinstance(node, ast.ClassDef):
                lines.append(f"  class {node.name}({', '.join(ast.unparse(b) for b in node.bases)}):")
                for item in node.body:
                    if isinstance(item, ast.AnnAssign):
                        lines.append(f"      {ast.unparse(item)[:120]}")
                    elif isinstance(item, ast.FunctionDef) and not item.name.startswith("_"):
                        lines.append(f"      def {item.name}({ast.unparse(item.args)})")
            elif isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id.isupper() for t in node.targets):
                value = ast.unparse(node.value)
                lines.append(f"  {ast.unparse(node.targets[0])} = {value if len(value) <= 60 else '...'}")
        name = path.relative_to(ROOT).as_posix()
        if lines and re.search(rf"\b{path.stem}\b", near):
            out += [name] + lines
        elif lines:
            out.append(f"{name}: " + ", ".join(re.findall(r"^  (?:def |class )?(\w+)", "\n".join(lines), re.M)))
    return "\n".join(out) or "(no code yet)"


def build_prompt(task, writable, previous=None, failure="", partial=frozenset()):
    """Stable parts first, so Ollama can reuse its cached prompt on retries; previous: the model's last files."""
    previous = previous or {}
    parts = [f"# Task {task['id']}: {task['title']} (complexity {task.get('complexity', 'M')})",
             f"Objective: {objective(task)}", f"Expected behaviour: {behaviour(task)}"]
    if task.get("hint"):
        parts.append(f"Implementation guidance: {task['hint']}")
    deps = [TASKS[n] for n in task.get("needs", []) if n in TASKS]
    if deps:  # their behaviour names the functions to reuse
        parts.append("Builds on finished tasks (reuse what they provide):\n" + "\n".join(
            f"- {d['id']} {d['title']}: {behaviour(d)[:300]}" for d in deps))
    if task.get("test"):
        parts.append(f"Write tests in {task['test']}. They must fail without your implementation and pass with it.")
    parts.append("Acceptance check. It fails now and must pass after your change:\n```python\n"
                 + textwrap.dedent(task["check"]).strip() + "\n```")
    parts.append("Existing project code (signatures; of files this task does not mention only the names):\n" + api_map(task))
    parts.append("Project files (names only):\n" + project_listing())
    for path in task["context"]:
        parts.append(f"Read-only file {path}:\n```\n{read(path) or '(missing)'}\n```")
    for path in writable:
        if path in previous:
            parts.append(f"Your previous version of {path} (fix it):\n```\n{previous[path]}\n```")
        else:
            current = read(path)
            parts.append(f"File you may write: {path}\n" + ("(new file)" if current is None else f"```\n{current}\n```"))
    parts += [f"Your finished {path} (it meets the specification and stays as it is):\n```\n{code}\n```"
              for path, code in previous.items() if path not in writable]
    if failure:
        parts.append("## Your previous attempt failed\n" + failure
                     + "\nFix exactly this problem in your previous version above. Keep everything that already works. "
                     "A file you do not send again stays as it is above."
                     + (" Of a long file send only the places that still have to change." if partial & set(previous) else ""))
    # Small models lose the task behind long file listings; repeat it last, right before they answer.
    parts.append(f"Reminder of the change to make: {behaviour(task)}"
                 + (f"\nHow: {task['hint']}" if task.get("hint") else ""))
    parts += [PLACES.format(p) for p in writable if p in partial]
    parts.append("Files you may write: " + ", ".join(
        p + (" (only its changed places)" if p in partial else " (complete file)") for p in writable)
        + (f". Your first answer must contain both the code and its test {task['test']}." if task.get("test") and not previous else ""))
    return "\n\n".join(parts)


def slips(path, old, new, limit=25):
    """What a rewritten file lost or holds twice: small models skip or repeat blocks of a long file without noticing."""
    had, have = (Counter(line.strip() for line in text.splitlines()) for text in (old, new))
    lost, kept, note, added = [], "", "", [code for code in have if code not in had]
    for line in old.splitlines():
        code = line.strip()
        if not code or code.startswith("#") or code not in have and difflib.get_close_matches(code, added, 1, 0.7):
            continue  # empty, a comment, or only changed a little
        if code in have:
            kept, run = code, False
        else:
            if not lost or not run:
                lost.append(f"(after the line `{kept}`)" if kept else "(at the top)")
            lost.append(line)
            run = True
    if lost:
        note += (f"\nLines of the original {path} that your version no longer has. Put back every one that your task "
                 "does not change or remove, at the same place:\n" + "\n".join(lost[:limit]))
    twice = [code for code in have if len(code) > 20 and have[code] > had[code] > 0]
    if len(twice) > 3:  # a whole block, not a line that is simply needed again
        note += f"\nYour {path} contains a block twice. Keep one copy of the block with these lines:\n" + "\n".join(twice[:3])
    return note


def strayed(task, old, new):
    """Does the new version change a function or class that the task does not name? A small model repeats a file from
    memory: it dropped the full stop of a sentence in the next function, four times out of four."""
    try:
        was, now = ({n.name: ast.dump(n) for n in ast.parse(text).body if hasattr(n, "name")} for text in (old, new))
    except (SyntaxError, ValueError):
        return False
    named = set(re.findall(r"\w+", f"{behaviour(task)} {task.get('hint', '')} {task['check']}"))
    return any(now.get(name) != code for name, code in was.items() if name not in named)


def elsewhere(task, path, old, new):
    """A note if the change is in other functions than those the task names in this file, or ''."""
    try:
        was, now = ({n.name: n for n in ast.parse(text).body if hasattr(n, "name")} for text in (old, new))
    except (SyntaxError, ValueError):
        return ""
    words = set(re.findall(r"\w+_\w+", f"{behaviour(task)} {task.get('hint', '')}"))
    changed = [n for n in was if n not in now or ast.dump(now[n]) != ast.dump(was[n])]
    named = [n for n in was if n in words]
    if not named or not changed or set(named) & set(changed):
        return ""
    # Told only the name, the model copied that function without the change; with its last lines it put the change there.
    code = old.splitlines()
    ends = [f"These are the last lines of {n}:\n" + "\n".join(
        [line for line in code[was[n].lineno - 1:was[n].end_lineno] if line.strip()][-3:]) for n in named]
    return (f"\nIn {path} your change is in {' and '.join(changed)}, but the task is about {' and '.join(named)}, which you "
            f"left as it was. Make the same change in {' and '.join(named)}. " + "\n".join(ends))


TEST_OWNERS = {}  # test file -> backlog task that created it; filled in main()
FINISHED = set()  # ids of the tasks done so far; filled in main()
MAX_EXTRA_TESTS = 2
# When one of these came back unchanged, only 5 of 223 recorded further attempts solved the task: the next task is a
# better use of the time, and a later run tries this one again with other seeds.
STUCK = re.compile(r"The acceptance check failed|The full test suite failed\. Your change broke|Your change breaks|\S+ is not valid (?:Python|JSON)")
FAILED_TEST = re.compile(r"^(?:FAILED|ERROR) (tests/[\w/.-]+\.py)", re.M)
MODULE = re.compile(r"(meeting_notes|evaluation)/.*\.py$")


def syntax_error(files):
    """Which written Python or JSON file cannot be read, and where, or ''. The page of a broken app.py only seems to lack its buttons."""
    for path, text in files.items():
        kind = {"py": "Python", "json": "JSON"}.get(path.rpartition(".")[2])
        if kind:
            try:
                (ast.parse if kind == "Python" else json.loads)(text)
            except (SyntaxError, ValueError) as e:
                line = getattr(e, "lineno", None) or 1
                near = "\n".join(text.splitlines()[max(line - 4, 0):line + 1])
                twice = ("\nA change block has exactly one line =======: above it the old lines, below it the new ones. Send the block "
                         "again without the second =======." if re.search(r"^={7}$", text, re.M) else "")
                return f"{path} is not valid {kind}: {getattr(e, 'msg', e)}. The mistake is in or just above these lines:\n{near}{twice}"
    return ""


def without_extra_brackets(text):
    """A long JSON file of a small model often ends with one closing bracket too many. Nothing else is cut."""
    text = text.strip()
    try:
        end = json.JSONDecoder().raw_decode(text)[1]
    except ValueError:
        return text + "\n"
    return (text if text[end:].strip("]} \t\r\n") else text[:end]) + "\n"


def twin_function(files, before):
    """New functions and classes that another module of the app already has, each with the line that imports it, or ''.
    Copies drift apart: a later correction reaches only one of them, and an object of a copied class is not the real one."""
    def defines(text, name):
        return re.search(rf"^(?:def|class) {name}\b", text or "", re.M)
    twins = []
    for path, text in files.items():
        if re.match(r"meeting_notes/\w+\.py$", path):
            for kind, name in re.findall(r"^(def|class) (?!main\b)([A-Za-z]\w*)", text, re.M):  # each command has its own main()
                for home in homes(name):
                    other = home.replace(".", "/") + ".py"
                    if other != path and not defines(before.get(path), name) and (other not in files or defines(files[other], name)):
                        twins.append(f"{path} defines {name}, but {other} already has this {'class' if kind == 'class' else 'function'}. "
                                     f"Do not write it again: remove it from {path} and add the line from {home} import {name}")
    return "\n".join(dict.fromkeys(twins))


def doubled_line(files, before):
    """The note about an app line that now stands twice directly after each other, or ''.
    It is harmless at first, but the next task that has to add something beside this line finds two places."""
    def doubled(text):
        lines = (text or "").splitlines()
        return Counter(a.strip() for a, b in zip(lines, lines[1:])
                       if a == b and len(a.strip()) >= 12 and not a.startswith(("from ", "import ")))  # repaired() drops a second import
    return "\n".join(f"In {path} this line now stands twice directly after each other. Write it only once: {line}"
                     for path, text in files.items() if re.match(r"(?!tests/).*\.py$", path) for line in doubled(text) - doubled(before.get(path)))


def misplaced_copy(files, before):
    """(file, message) when an answer wrote a function of the file a second time, inside another function. Nothing uses that copy,
    and a later change may land in it instead of the real one."""
    def copies(text):
        tree = ast.parse(text or "")
        top = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
        return {(f.name, o.name) for o in tree.body if isinstance(o, ast.FunctionDef)
                for f in ast.walk(o) if f is not o and isinstance(f, ast.FunctionDef) and f.name in top}
    for path, text in files.items():
        if re.match(r"(?!tests/).*\.py$", path):
            for name, outer in sorted(copies(text) - copies(before.get(path))):
                return path, (f"Your answer wrote the function {name} a second time, inside the function {outer} in {path}. "
                              f"The file is shown as it was before: change the function {name} that is already there.")


def slipped(out, test):
    """A failure of this test file comes from a slip in the new code, which is never a deliberate change of behaviour."""
    failures = re.split(r"^_{3,} .+ _{3,}$", out.split(" short test summary ")[0], flags=re.M)
    return any(Path(test).name in f and re.search(r"\b(NameError|UnboundLocalError|SyntaxError|IndentationError): ", f)
               for f in failures[1:])


def lost_tests(task, files, before, outdated):
    """(older test file, message) when an answer dropped a test from it. An outdated test may get a new name; none may go."""
    for p in files:
        if p.startswith("tests/") and p not in task["files"]:
            had, have = (re.findall(r"^\s*def (test_\w+)", c, re.M) for c in (before[p], files[p]))
            gone = [n for n in had if n not in have]
            if len(have) < len(had) or any((p, n) not in outdated for n in gone):
                return p, f"Your version of {p} lost these tests: {', '.join(gone)}. Every test of an older file must stay; change only the outdated ones."


def as_test(task, code):
    """Checks without a test function, as one test of this task."""
    return f"def test_{re.sub(r'[^0-9a-z]', '_', task['id'].lower())}():\n" + textwrap.indent(textwrap.dedent(code).strip(), "    ") + "\n"


def with_check(text, outdated, owner):
    """A test file whose outdated functions give way to the acceptance check of the task it belongs to; all others stay."""
    tests = [n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]
    if all(n.name in outdated for n in tests):  # nothing else in it, or checks without any function
        return as_test(owner, owner["check"])
    lines = text.splitlines()
    for n in reversed([n for n in tests if n.name in outdated]):
        del lines[min([n.lineno, *(d.lineno for d in n.decorator_list)]) - 1:n.end_lineno]
    return "\n".join(lines).rstrip() + "\n\n\n" + as_test(owner, owner["check"])


def broken_by(task, files, before, stats):
    """The first finished task whose own check this change broke, with the output, or None. Its test may be too weak to notice."""
    changed = {p for p, c in files.items() if c.strip() != (before[p] or "").strip()}
    stats["updated_tests"] = sorted(changed - set(task["files"]))
    owners = {o["id"]: o for o in (TEST_OWNERS.get(p) for p in stats["updated_tests"]) if o and o["id"] != task["id"]}
    shared = {i: TASKS[i] for i in sorted(FINISHED & set(TASKS)) if i != task["id"] and changed & set(TASKS[i]["files"])
              and "OLLAMA_MODEL" not in TASKS[i]["check"]}
    earlier = list({**shared, **owners}.values())
    with ThreadPoolExecutor(4) as pool:
        failed = [t for t, (rc, _) in zip(earlier, pool.map(acceptance, earlier)) if rc]
    for t in list(failed):
        rc, out = acceptance(t)  # alone, because checks that run side by side can disturb each other
        if rc:
            write_all(before)
            rc_before, _ = acceptance(t)
            write_all(files)
            if rc_before == 0:
                return t, out
        else:
            failed.remove(t)
    stats["original_checks"] = [i for i in owners if i not in {t["id"] for t in failed}]
    stats["rechecked"] = len(earlier) - len(failed)


def develop(task, model, stats):
    """Try a task up to MAX_ATTEMPTS times. Returns (status, detail, written files).

    If existing tests fail, the next attempt may update them (at most MAX_EXTRA_TESTS files), because a
    task can deliberately change behaviour an older test checked. The commit message names them.
    """
    rc, out = acceptance(task)
    if rc == 0:
        return "blocked", ALREADY_PASSES + ", so there is nothing meaningful to commit", {}
    writable = list(task["files"])
    before = {p: read(p) for p in writable}
    failure, last_error, previous, partial = "", "", {}, {p for p in writable if in_parts(p, before[p])}
    files, own, placed = {}, task.get("test"), set()  # placed: files where the model itself named what goes out
    test_only = []  # the code already meets the specification: the next answer may only change these tests
    failed, outdated = [], set()  # the test files and functions that failed in the last run of all tests
    ready = as_test(task, task["check"])  # the acceptance check as a test file
    tries = REAL_MODEL_ATTEMPTS if "OLLAMA_MODEL" in task["check"] else MAX_ATTEMPTS
    for attempt in range(1, tries + 1):
        write_all(before)
        stats["attempts"] = attempt
        t0 = time.time()
        locked, test_only = test_only, []
        may = locked or writable
        try:
            text, meta = chat(stats["model"], build_prompt(task, may, previous, failure, partial), attempt)
        except Exception as e:  # noqa: BLE001 - any model failure is retried and reported
            failure = f"(model call failed: {e})"
            stats["log"].append(f"attempt {attempt}: model call failed: {e}")
            continue
        stats["model_seconds"] += time.time() - t0
        stats["prompt_tokens"] += meta.get("prompt_eval_count", 0)
        stats["output_tokens"] += meta.get("eval_count", 0)
        stats["eval_seconds"] += meta.get("eval_duration", 0) / 1e9
        files = parse_files(text, partial)
        stray = sorted(set(files) - set(may))
        files, notes = {p: c for p, c in files.items() if p in may}, ""
        bases = {p: previous.get(p, before[p]) for p in files}
        files = {p: c if bases[p] else EDIT.sub(r"\2", c) for p, c in files.items()}  # a new file has no places to change
        places = {p for p, c in files.items() if EDIT.search(c) and bases[p]}  # also in a file asked for as a whole
        placed = placed - set(files) | places
        for p in sorted(partial & set(files) | places):
            files[p], note = merge(p, bases[p], files[p])
            notes += note
        files |= {p: without_extra_brackets(c) for p, c in files.items() if p.endswith(".json")}
        problem, newly_writable, spoiled, meets_check = None, [], "", False
        for p in sorted(places):  # a broken file was hardly ever repaired piece by piece: its last sound version comes back
            if (error := syntax_error({p: files[p]})) and not syntax_error({p: bases[p]}):
                spoiled = spoiled or error
                notes += (f"\nYour changes of {p} were set aside, because they broke it: above stands the file without them. Make them "
                          "once more and send only the changed places, every new or changed function whole.")
                del files[p]
                partial |= {p} if not p.startswith("tests/") else set()
        for p in [p for p in files if p.startswith("tests/") and p in previous]:
            if syntax_error({p: files[p]}) and not syntax_error({p: previous[p]}):
                del files[p]  # a slip while repeating a test must not spoil the whole answer: its last version stays
        if own in files and "def test_" not in files[own]:
            files[own] = as_test(task, files[own])  # pytest runs only functions, so checks without one go into one
        while not locked and (lost := lost_tests(task, files, before, outdated)):
            files.pop(lost[0])  # the original stays and decides whether the rest of the answer is right
            previous.pop(lost[0], None)
            notes += "\n" + lost[1]
        if files or locked:  # a retry often sends only the corrected file; the others stay as the model last wrote them
            files = {**previous, **files}
        untested = own and (syntax_error({own: files[own]}) if own in files else f"You must write the test file {own}.")
        if untested and any(not p.startswith("tests/") for p in files):
            stats["own_test_failures"] = stats.get("own_test_failures", 0) + 1
            if stats["own_test_failures"] > 1 or attempt == tries:
                files[own], untested = ready, ""  # it cannot get its test right, but its code may be: the check itself becomes the test
        if spoiled:
            problem, test_only = spoiled, locked
        elif not files:
            problem = "No usable FILE blocks were found. Use the exact reply format."
        elif untested:
            problem, test_only, code = untested, locked, {p: c for p, c in files.items() if p != own}
            if not (syntax_error(code) or twin_function(code, before) or doubled_line(code, before) or misplaced_copy(code, before)):
                write_all(code)
                if acceptance(task)[0] == 0:  # the code is right: do not let the model write it all again
                    problem, test_only = f"The acceptance check passes. Keep the rest and write only {own}. {untested}", [own]
        elif broken := syntax_error(files) or twin_function(files, before) or doubled_line(files, before):
            problem, test_only = broken, locked
        elif lost := lost_tests(task, files, before, outdated) or misplaced_copy(files, before):
            problem, test_only = lost[1], locked
            files.pop(lost[0])
            previous.pop(lost[0], None)  # the next prompt shows the original again
        else:
            write_all(files)
            if fixed := {p: c for p in files if p.endswith(".py") and (c := repaired(p, before.get(p), files[p])) != files[p]}:
                files |= fixed
                write_all(fixed)
            rc, out = acceptance(task)
            if rc:
                problem = "The acceptance check failed:\n" + out
            else:
                meets_check = True
                impl = {p: before[p] for p in files if not p.startswith("tests/")}

                def check_as_test():
                    """The code meets the specification, but the model's test keeps contradicting or missing it: keep the
                    acceptance check itself as the regression test (stated in the commit)."""
                    stats["own_test_failures"] = stats.get("own_test_failures", 0) + 1
                    if not impl or stats["own_test_failures"] < 2 and attempt < tries:
                        return False
                    write_all({**impl, own: ready})  # old implementation, check-as-test
                    rc_old, _ = pytest(own)
                    write_all({p: files[p] for p in impl})
                    if rc_old in (0, 5):
                        return False
                    files[own] = ready
                    stats["red_green"] = "the acceptance check, kept as the test, fails on the old code and passes on the new code"
                    return True

                if task.get("test") and impl:
                    write_all(impl)  # put the old implementation back and run only the new test
                    rc, out = pytest(task["test"])
                    write_all({p: files[p] for p in impl})
                    if rc not in (0, 5):
                        stats["red_green"] = "new test fails on the old code and passes on the new code"
                    elif not check_as_test():
                        test_only = [own]
                        problem = (f"Your test {task['test']} still passes without your implementation, so it does not "
                                   "detect the missing behaviour. Test the behaviour the task asks for.")
                if not problem:
                    rc, out = pytest()
                    if rc not in (0, 5) and own in FAILED_TEST.findall(out) and check_as_test():
                        rc, out = pytest()
                    if rc not in (0, 5):
                        problem = "The full test suite failed:\n" + out
                        broken = [TEST_OWNERS[f] for f in dict.fromkeys(FAILED_TEST.findall(out))
                                  if f in TEST_OWNERS and f not in task["files"]]
                        if broken:  # say which earlier feature the change broke, in words, not just a bare assert
                            problem = ("The full test suite failed. Your change broke an existing feature that must keep "
                                       "working: " + "; ".join(f"{o['id']} {o['title']} ({behaviour(o)})" for o in broken)
                                       + "\n" + out)  # one line: summarize() keeps the first line
                        if set(FAILED_TEST.findall(out)) == {own}:
                            test_only = [own]
                            problem = (f"The acceptance check passes, but your own new test file {own} fails, "
                                       "so the test itself is probably wrong. Keep the implementation. Fix or delete the "
                                       "failing test functions listed below; one test that checks the same things as the "
                                       f"acceptance check is enough:\n{out}\nIf unsure, write {own} as exactly:\n"
                                       f"```python\n{ready}```")
                        again, failed = failed, sorted(set(FAILED_TEST.findall(out)))
                        outdated |= set(re.findall(r"^FAILED (tests/\S+?\.py)::(\w+)", out, re.M))
                        if (failed and set(failed) <= set(again) and all(f in TEST_OWNERS and f in writable and f not in task["files"] for f in failed)
                                and all("OLLAMA_MODEL" not in o["check"] and acceptance(o)[0] == 0 for o in broken)):
                            # The model had its chance to repair the code. The specifications of both tasks hold, so
                            # only the older test is out of date (stated in the commit).
                            test_only, swapped, rc = failed, {}, 1
                            if locked == failed or attempt == tries:  # nor could it correct that test
                                swapped = {f: with_check(files.get(f) or before[f], {n for p, n in outdated if p == f}, TEST_OWNERS[f])
                                           for f in failed}
                                write_all(swapped)
                                rc, passed = pytest()
                            if rc in (0, 5):
                                files |= swapped
                                stats["tests"], stats["replaced_tests"], problem = passed.splitlines()[-1], failed, None
                            else:
                                problem = ("The acceptance check passes, and the original checks of "
                                           f"{', '.join(o['id'] for o in broken)} still pass, too. Only an older test is out of date, "
                                           "because it expects what your task changes on purpose. Keep the implementation. In "
                                           f"{', '.join(failed)} change only the failing test functions listed below, so that they "
                                           f"expect the new behaviour, and keep all other tests as they are:\n{out}")
                        room = MAX_EXTRA_TESTS - (len(writable) - len(task["files"]))
                        newly_writable = [f for f in dict.fromkeys(FAILED_TEST.findall(out)) if f not in writable
                                          and (ROOT / f).exists() and not slipped(out, f)][:max(room, 0)]
                    else:
                        stats["tests"] = out.splitlines()[-1] if out else "no tests"
        if problem is None:
            earlier = broken_by(task, files, before, stats)
            if earlier:
                problem = (f"Your change breaks the original requirement of task {earlier[0]['id']} ({earlier[0]['title']}): "
                           f"{behaviour(earlier[0])} Its acceptance check passed before and now fails:\n{earlier[1]}")
            else:
                stats["test_from_check"] = files.get(own) == ready
                return "done", f"passed on attempt {attempt}", files
        lines = problem.splitlines()  # a check that runs pytest itself: the error of that inner run counts
        reason = next((l[10:].strip() for l in lines if re.match(r"E {9}E ", l)),
                      next((l.strip() for l in lines if l.startswith("E ")), lines[0]))
        error = f"{problem.splitlines()[0]} {reason[:200]}"
        stats["log"].append(f"attempt {attempt}: {error}")
        stats["last_problem"] = problem[:2000]
        error = re.sub(r"\b(0x)?[0-9a-f]{8,}\b", "", error)  # addresses and ids differ every time
        if error == last_error and STUCK.match(error):
            break
        last_error = error
        if newly_writable:
            for f in newly_writable:
                before[f] = read(f)
            writable += newly_writable
            problem += ("\n\nThese existing tests now fail: " + ", ".join(newly_writable) + ". If your task deliberately "
                        "changes the behaviour they check, update those tests (you may now write them). Otherwise fix "
                        "your code so they pass. Never delete checks of behaviour your task does not change.")
        if stray:
            problem += f"\n(Ignored files you may not write: {', '.join(stray)})"
        failure = summarize(problem)
        # Told which lines are missing, small models repeat the file and leave them out again: they get the original back.
        reset = {p for p, c in files.items() if re.match(r"The full test suite failed\. Your change broke|Your change breaks", problem)
                 and before.get(p) and p not in partial and MODULE.match(p)
                 and ("no longer has" in slips(p, before[p], c) or strayed(task, before[p], c))}
        if reset:
            partial |= reset
            failure += (f"\nYour {' and '.join(sorted(reset))} lost or changed lines of the original that other features need, so it was set aside: "
                        "above stands the original again. Make the change of your task in it once more and send only the changed places.")
        if not problem.startswith("The acceptance check passes"):  # there the code is right and only its test is wrong
            failure += "".join(slips(p, before[p], c) for p, c in files.items()
                               if before.get(p) and p.endswith(".py") and not p.startswith("tests/")
                               and p not in placed | reset and c != before[p])
            failure += "".join(elsewhere(task, p, before[p], c) for p, c in files.items()
                               if before.get(p) and p.endswith(".py") and not p.startswith("tests/"))
        failure += notes
        copied = [p for p, c in files.items() if p in task["files"] and before.get(p) and c.strip() == before[p].strip()]
        if copied:  # small models often repeat a long file and forget the change: ask for the changed functions only
            partial |= {p for p in copied if MODULE.match(p)}
            if not meets_check:  # otherwise the file needs no change and the problem is another one
                failure += f"\nYou returned {', '.join(copied)} without any change, so the behaviour is still missing."
        if files and not spoiled and all(previous.get(p) == c for p, c in files.items()):
            failure += "\nYour last answer repeated the previous code exactly, so it failed the same way. Take a different approach."
        if newly_writable:  # keep the instruction about old tests, which summarize() would drop
            failure += "\n" + problem[problem.index("These existing tests now fail"):].split("\n(Ignored")[0]
        previous = {p: c for p, c in {**previous, **files}.items() if p not in reset}
    write_all(before)
    return "blocked", f"still failing after {stats['attempts']} attempts: {stats['log'][-1] if stats['log'] else 'unknown'}", {}


def commit(task, files, stats, model, run_url):
    ops.git("add", "--", *files)
    why = textwrap.fill(objective(task), 72)
    updated = stats.get("updated_tests") or []
    msg = (f"{task['id']}: {task['title']}\n\n{why}\n\nDeliverable: {behaviour(task)}\n"
           f"Acceptance check: failed before this change and passes after it.\n"
           + (f"Test check: {stats['red_green']}.\n" if stats.get("red_green") else "")
           + ("Test note: the model's own test kept contradicting the specification, so the task's acceptance "
              "check is kept as its regression test.\n" if stats.get("test_from_check") else "")
           + (f"Updated existing tests for the changed behaviour: {', '.join(updated)}\n" if updated else "")
           + (f"Test note: what {', '.join(stats['replaced_tests'])} expected is out of date, so the acceptance check of its own "
              "task takes the place of the outdated test.\n" if stats.get("replaced_tests") else "")
           + (f"Original acceptance checks still pass: {', '.join(stats['original_checks'])}\n"
              if stats.get("original_checks") else "")
           + (f"Checks of earlier tasks that share these files: {stats['rechecked']} still pass.\n"
              if stats.get("rechecked") else "")
           + f"Tests: {stats.get('tests', 'not run')}\n\n"
           f"Task-ID: {task['id']}\nModel: {model} (Ollama, local CPU inference)\nAutomated-by: {run_url}\n")
    now = dt.datetime.now(ops.TZ).isoformat(timespec="seconds")  # GitHub counts a commit for the date in its own time zone
    env = {**os.environ, "GIT_AUTHOR_DATE": now, "GIT_COMMITTER_DATE": now,
           "GIT_AUTHOR_NAME": ops.AUTHOR[0], "GIT_AUTHOR_EMAIL": ops.AUTHOR[1],
           "GIT_COMMITTER_NAME": ops.BOT[0], "GIT_COMMITTER_EMAIL": ops.BOT[1]}
    subprocess.run(["git", "commit", "-q", "-F", "-"], cwd=ROOT, input=msg, text=True, encoding="utf-8",
                   env=env, check=True)
    return ops.git("rev-parse", "HEAD")


def candidates(backlog, earlier):
    """Earlier tasks that today's main tasks build on, then today's main tasks, the other unfinished main
    tasks, today's reserves and earlier reserves. A slow runner reaches seven before retrying old failures."""
    today = backlog["tasks"]
    old = [t for b in earlier for t in b["tasks"]]
    known, wanted = {t["id"]: t for t in old}, set()
    stack = [n for t in today if not t["reserve"] for n in t["needs"]]
    while stack:
        n = stack.pop()
        if n in known and n not in wanted:
            wanted.add(n)
            stack += known[n]["needs"]
    main = [t for t in old if not t["reserve"]]
    return ([t for t in old if t["id"] in wanted] + [t for t in today if not t["reserve"]]
            + [t for t in main if t["id"] not in wanted] + [t for t in today if t["reserve"]]
            + [t for t in old if t["reserve"] and t["id"] not in wanted])


def environment(model):
    try:
        with urllib.request.urlopen(f"{OLLAMA}/api/version", timeout=10) as r:
            version = json.load(r).get("version", "?")
    except OSError:
        version = "unreachable"
    cpu = platform.processor() or "?"
    if Path("/proc/cpuinfo").exists():
        m = re.search(r"model name\s*:\s*(.+)", Path("/proc/cpuinfo").read_text())
        cpu = m.group(1) if m else cpu
    mem = ""
    if Path("/proc/meminfo").exists():
        kb = int(re.search(r"MemTotal:\s+(\d+)", Path("/proc/meminfo").read_text()).group(1))
        mem = f", {kb / 1048576:.1f} GiB RAM"
    return f"model `{model}`, Ollama {version}, {os.cpu_count()} CPUs ({cpu}){mem}, {platform.platform()}"


def release_checks(out=""):
    """For the release (read-only job): re-run every acceptance check on HEAD, including tasks
    without a commit of their own because earlier work already satisfied them. The README marks a feature as available only when the checks of its tasks pass here."""
    tasks = {t["id"]: t for f in sorted((ROOT / "backlog").glob("2027-*.toml")) for t in ops.load_backlog(f)["tasks"]}
    results = {}
    done = ops.done_ids("HEAD")
    for tid in sorted(tasks):
        rc, _ = acceptance(tasks[tid])
        results[tid] = "passed" if rc == 0 else "failed"
        print(f"{tid}: {results[tid]}", flush=True)
    text = json.dumps(results, separators=(",", ":"))
    if out:
        Path(out).write_text(text, encoding="utf-8")
    ops.outputs(results=text)
    passed = {t for t, r in results.items() if r == "passed"}
    failed = sorted((done & set(tasks)) - passed)
    ops.summary(f"Release checks: {len(passed)} of {len(results)} backlog tasks pass their acceptance "
                f"checks on HEAD." + (f" Committed but failing: {', '.join(failed)}." if failed else ""))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--backlog", default="")
    p.add_argument("--date", default="")
    p.add_argument("--model", default="")
    p.add_argument("--release-checks", action="store_true",
                   help="re-run the acceptance check of every backlog task on HEAD and report pass or fail")
    p.add_argument("--earlier-dir", default="", help="backlog folder for carry-over tasks (scheduled mode)")
    p.add_argument("--max-tasks", type=int, default=ops.TARGET, help="stop after this many new commits")
    p.add_argument("--budget-minutes", type=float, default=230, help="start no new task after this")
    p.add_argument("--skip", default="", help="comma-separated task IDs already blocked in this run")
    p.add_argument("--tasks", default="", help="benchmark: comma-separated task IDs to attempt, in order")
    p.add_argument("--out", default="")
    a = p.parse_args()
    if a.release_checks:
        return release_checks(a.out)
    if not (a.backlog and a.date and a.model):
        p.error("--backlog, --date and --model are required")
    skip = {i for i in a.skip.split(",") if i}
    started = time.time()
    day = dt.date.fromisoformat(a.date)
    backlog = ops.load_backlog(ROOT / a.backlog)
    earlier = []
    if a.earlier_dir:
        earlier = [ops.load_backlog(f) for f in sorted((ROOT / a.earlier_dir).glob("*.toml"))
                   if dt.date.fromisoformat(f.stem) < day]
    known = {t["id"] for b in [backlog, *earlier] for t in b["tasks"]}
    every = [ops.load_backlog(f) for f in sorted((ROOT / "backlog").glob("*.toml"))] + [backlog]
    TEST_OWNERS.update({t["test"]: t for b in every for t in b["tasks"] if t.get("test")})
    TASKS.update({t["id"]: t for b in every for t in b["tasks"]})
    run_url = os.environ.get("RUN_URL", "local run")
    FINISHED.clear()
    FINISHED.update(ops.done_ids("HEAD"))
    done = FINISHED  # grows with every finished task
    count = len(ops.qualifying("HEAD", day, known))
    pending = [t for t in candidates(backlog, earlier) if t["id"] not in done and t["id"] not in skip]
    if a.tasks:  # benchmark mode: exactly these backlog tasks, in this order
        pending = [TASKS[i] for i in a.tasks.split(",") if i]
        known |= set(TASKS)
    target = len(pending) if a.tasks else ops.day_cap(day)  # a benchmark attempts every listed task
    results, made = [], 0
    env_line = environment(a.model)
    print(f"Environment: {env_line}\nAlready done today: {count}", flush=True)
    progress = True
    while progress and count < target and made < a.max_tasks:
        progress = False
        for task in list(pending):
            if count >= target or made >= a.max_tasks:
                break
            if (time.time() - started) / 60 > a.budget_minutes:
                results.append({"id": task["id"], "status": "not started", "detail": "time budget used up"})
                progress = False
                break
            if any(n not in done for n in task["needs"]):
                continue
            pending.remove(task)
            stats = {"model": a.model, "attempts": 0, "model_seconds": 0.0, "eval_seconds": 0.0,
                     "prompt_tokens": 0, "output_tokens": 0, "log": []}
            t0 = time.time()
            print(f"--- {task['id']}: {task['title']}", flush=True)
            status, detail, files = develop(task, a.model, stats)
            row = {"id": task["id"], "title": task["title"], "status": status, "detail": detail,
                   "seconds": round(time.time() - t0), **{k: v for k, v in stats.items() if k != "model"}}
            if status == "done":
                row["sha"] = commit(task, files, stats, a.model, run_url)
                done.add(task["id"])
                count += 1
                made += 1
                progress = True
            elif detail.startswith(ALREADY_PASSES):
                # Earlier work already covers it: no commit and no count, but tasks that need it can go ahead.
                row["status"] = "already satisfied"
                done.add(task["id"])
                progress = True
            print(json.dumps(row), flush=True)
            results.append(row)
    for task in pending:
        missing = [n for n in task["needs"] if n not in done]
        if missing and not task["reserve"] and task["date"] == backlog["date"]:
            results.append({"id": task["id"], "status": "blocked", "detail": f"waiting on {', '.join(missing)}"})
    elapsed = time.time() - started
    blocked = skip | {r["id"] for r in results if r["status"] == "blocked" and not r["detail"].startswith("waiting on")}
    ops.outputs(made=made, count=count, blocked=",".join(sorted(blocked)))
    if a.out:
        Path(a.out).write_text(json.dumps({"environment": env_line, "minutes": round(elapsed / 60, 1),
                                           "count": count, "results": results}, indent=2), encoding="utf-8")
    lines = [f"### Development run for {day}", f"Environment: {env_line}",
             f"Wall time: {elapsed / 60:.1f} min. Qualifying commits for {day} on this branch: {count} (at least {ops.TARGET}).",
             "", "| Task | Result | Attempts | Minutes | Output tokens | tok/s | Detail |", "|---|---|---|---|---|---|---|"]
    for r in results:
        tps = r["output_tokens"] / r["eval_seconds"] if r.get("eval_seconds") else 0
        lines.append(f"| {r['id']} | {r['status']} {r.get('sha', '')[:7]} | {r.get('attempts', '')} | "
                     f"{r.get('seconds', 0) / 60:.1f} | {r.get('output_tokens', '')} | {tps:.1f} | {r['detail'][:150]} |")
    ops.summary("\n".join(lines))


if __name__ == "__main__":
    main()
