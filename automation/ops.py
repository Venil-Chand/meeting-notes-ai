"""Workflow helpers: date window, task counting, change validation and reports.

Standard library and git only, so the publish job (which holds write access)
never imports or runs project code. Run with `python -I automation/ops.py ...`.
"""
import argparse
import base64
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Pacific/Auckland")
WINDOW = (dt.date(2027, 1, 20), dt.date(2027, 2, 14))
TARGET = 7
AUTHOR = ("Venil-Chand", "265229104+Venil-Chand@users.noreply.github.com")
BOT = ("github-actions[bot]", "41898282+github-actions[bot]@users.noreply.github.com")
# Paths the model may change. Everything else (automation, workflows, backlog, README) is owner-only.
ALLOWED = re.compile(r"^(meeting_notes/[\w/.-]+\.py|tests/[\w/.-]+\.(py|txt|json|md)|docs/[\w/.-]+\.md|evaluation/[\w/.-]+\.(py|json|txt|md)|app\.py)$")
MAX_FILE_BYTES = 200_000
ROOT = Path(__file__).resolve().parent.parent
REPO = os.environ.get("GITHUB_REPOSITORY", "Venil-Chand/meeting-notes-ai")


def git(*args, check=True):
    p = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if check and p.returncode:
        sys.exit(f"git {' '.join(args)} failed:\n{p.stderr}")
    return p.stdout.strip()


def ref_exists(ref):
    return bool(git("rev-parse", "--verify", "--quiet", ref + "^{commit}", check=False))


def ahead_of_main(ref):
    """True when ref has commits that main can fast-forward to."""
    main = git("rev-parse", "origin/main")
    return ref_exists(ref) and git("rev-parse", ref) != main and git("merge-base", "origin/main", ref) == main


def auckland_today():
    return dt.datetime.now(TZ).date()


def in_window(day):
    return WINDOW[0] <= day <= WINDOW[1]


def day_cap(day):
    """Seven is the floor, not the ceiling: later runs keep working through unfinished tasks so carried-over
    work catches up. Only the last date stops at seven, so the release and final report happen once."""
    return TARGET if day == WINDOW[1] else 999


def load_backlog(path):
    data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    for t in data["tasks"]:
        t.setdefault("needs", [])
        t.setdefault("context", [])
        t.setdefault("reserve", False)
        t.setdefault("hint", "")
        t.setdefault("complexity", "M")
        t["date"] = data["date"]
    return data


def all_task_ids(backlog_dir="backlog"):
    return {t["id"] for p in sorted((ROOT / backlog_dir).glob("*.toml")) for t in load_backlog(p)["tasks"]}


def task_commits(rev, stop=None):
    """Commits in `rev` (minus `stop`) as dicts, newest first, including ones without a Task-ID."""
    # \x01/\x02 separators: str.strip() would eat \x1e/\x1f, which Python counts as whitespace
    fmt = "%H%x01%P%x01%aI%x01%an%x01%ae%x01%cn%x01%ce%x01%s%x01%(trailers:key=Task-ID,valueonly,separator=%x2C)%x02"
    out = git("log", f"--format={fmt}", rev, *([f"^{stop}"] if stop else []))
    commits = []
    for rec in filter(None, (r.strip("\n") for r in out.split("\x02"))):
        sha, parents, date, an, ae, cn, ce, subject, ids = rec.split("\x01")
        commits.append({
            "sha": sha, "parents": parents.split(), "date": dt.datetime.fromisoformat(date),
            "author": (an, ae), "committer": (cn, ce), "subject": subject,
            "ids": [i.strip() for i in ids.split(",") if i.strip()],
        })
    return commits


def qualifying(rev, day, known_ids=None):
    """Unique task commits authored on Auckland date `day`: one Task-ID, not a merge, known ID."""
    seen, rows = set(), []
    for c in reversed(task_commits(rev)):
        if len(c["ids"]) != 1 or len(c["parents"]) > 1 or c["date"].astimezone(TZ).date() != day:
            continue
        tid = c["ids"][0]
        if tid in seen or (known_ids is not None and tid not in known_ids):
            continue
        seen.add(tid)
        rows.append(c)
    return rows


def done_ids(rev):
    return {i for c in task_commits(rev) for i in c["ids"]}


def outputs(**kv):
    path = os.environ.get("GITHUB_OUTPUT")
    lines = "".join(f"{k}={v}\n" for k, v in kv.items())
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write(lines)
    print("".join(f"{k}={v if len(str(v)) < 200 else '<' + str(len(str(v))) + ' chars>'}\n" for k, v in kv.items()), end="")


def summary(md):
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write(md + "\n")
    else:
        print(md)


def run_suite(cwd):
    """Deterministic test suite. Exit code 5 means no tests yet, which is fine before day one."""
    env = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME", "USERPROFILE", "HOMEDRIVE", "HOMEPATH", "APPDATA",
                                                    "LOCALAPPDATA", "LANG", "SYSTEMROOT", "TEMP", "TMP")}
    env["PYTHONPATH"] = str(cwd)
    env["PYTHONUTF8"] = "1"
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=cwd, env=env,
                       capture_output=True, text=True, encoding="utf-8", timeout=1800)
    tail = (p.stdout + p.stderr).strip().splitlines()[-1:] or ["no output"]
    return p.returncode in (0, 5), tail[0]


# ---------------------------------------------------------------- commands

def cmd_gate(a):
    """Decide what this run does. Nothing here downloads the model or changes the repository."""
    day = auckland_today()
    closing = False  # this round only merges the previous date's tested work, or publishes a missing release
    if a.mode == "schedule":
        before = day - dt.timedelta(days=1)
        if a.closed != "true" and in_window(before) and (  # once per run: a merge that fails must not block today
                ahead_of_main(f"origin/auto/{before}")
                or before == WINDOW[1] and not git("tag", "-l", "v1.0.0", "final-report-*")):
            day, closing = before, True
        if not in_window(day):
            outputs(go="false")
            summary(f"Stopped: Auckland date {day} is outside {WINDOW[0]} to {WINDOW[1]}. Nothing was downloaded or changed.")
            return
        backlog, branch, target = f"backlog/{day}.toml", f"auto/{day}", "main"
    else:
        if not a.branch.startswith("rehearsal/"):
            sys.exit("Rehearsal branches must start with rehearsal/")
        backlog, branch, target = a.backlog, a.branch, a.branch + "-target"
    if not (ROOT / backlog).exists():
        outputs(go="false")
        summary(f"Stopped: backlog file {backlog} is missing.")
        return
    known = {t["id"] for t in load_backlog(ROOT / backlog)["tasks"]} | (all_task_ids() if a.mode == "schedule" else set())
    base = f"origin/{target}" if ref_exists(f"origin/{target}") else "origin/main"
    start = f"origin/{branch}" if ref_exists(f"origin/{branch}") else base
    landed = len(qualifying(base, day, known))
    on_branch = len(qualifying(start, day, known))
    # Seven or more already on the branch: skip the model; the verify step still runs the suite before any merge.
    if a.mode == "schedule":
        released = bool(git("tag", "-l", "v1.0.0", "final-report-*"))
        windows = day >= WINDOW[1] - dt.timedelta(days=1) and not released  # Windows verification on the last two dates
        evening = dt.datetime.now(TZ).hour >= 21  # too late for another run on this date
        final = day == WINDOW[1] and not released and (closing or evening or landed >= TARGET)
    else:
        windows, final = a.windows == "true", a.final == "true"
    cap = day_cap(day)
    develop = on_branch < cap and not closing
    outputs(go="true", date=day, backlog=backlog, branch=branch, target=target, base=base, start=start,
            landed=landed, on_branch=on_branch, cap=cap, need_model=str(develop).lower(),
            # a pending merge still needs Ollama for the real-model integration tests
            need_ollama=str(develop or landed < on_branch).lower(),
            windows=str(windows).lower(), final=str(final).lower(), closing=str(closing).lower())
    summary(f"Auckland date {day}: {landed} task commits landed on `{target}`, {on_branch} on `{branch}`; target {TARGET}."
            + (" This round only merges finished work and starts nothing new." if closing else ""))


def cmd_verify(a):
    """Count today's task commits on HEAD and run the full suite from a clean checkout of HEAD."""
    day = dt.date.fromisoformat(a.date)
    known = {t["id"] for t in load_backlog(ROOT / a.backlog)["tasks"]} | (all_task_ids() if a.mode == "schedule" else set())
    count = len(qualifying("HEAD", day, known))
    with tempfile.TemporaryDirectory() as tmp:
        wt = Path(tmp) / "verify"
        git("worktree", "add", "--detach", str(wt), "HEAD")
        try:
            ok, tail = run_suite(wt)
        finally:
            git("worktree", "remove", "--force", str(wt))
    ready = count >= TARGET and ok
    outputs(count=count, suite_ok=str(ok).lower(), suite=tail.replace("\n", " "), merge_ready=str(ready).lower())
    summary(f"Clean-checkout verification of HEAD: {count} qualifying commits for {day}; suite {'passed' if ok else 'FAILED'} ({tail}); merge ready: {ready}.")


def cmd_bundle(a):
    """Pack commits made in this run as base64 for the publish job (a job output, so no storage is used)."""
    if git("rev-parse", "HEAD") == git("rev-parse", a.since):
        outputs(new_commits=0)
        return
    n = int(git("rev-list", "--count", f"{a.since}..HEAD"))
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "work.bundle"
        git("bundle", "create", str(path), "HEAD", f"^{a.since}")
        data = base64.b64encode(path.read_bytes()).decode()
    if len(data) > 900_000:
        sys.exit("Bundle is too large for a job output (900 KB limit).")
    outputs(new_commits=n, bundle=data, tip=git("rev-parse", "HEAD"))


def validate(base, tip, known_ids):
    """Problems with commits in base..tip. Uses git metadata only; never runs the code."""
    problems = []
    if not ref_exists(tip):
        return ["tip commit missing"]
    if subprocess.run(["git", "merge-base", "--is-ancestor", base, tip], cwd=ROOT).returncode:
        return [f"{tip} does not build on {base}"]
    for c in task_commits(tip, base):
        s = c["sha"][:10]
        if len(c["parents"]) != 1:
            problems.append(f"{s}: merge commits are not allowed")
        if len(c["ids"]) != 1 or c["ids"][0] not in known_ids:
            problems.append(f"{s}: needs exactly one known Task-ID trailer, has {c['ids']}")
        if c["author"] != AUTHOR or c["committer"] != BOT:
            problems.append(f"{s}: unexpected author/committer {c['author']} / {c['committer']}")
        for line in git("diff-tree", "--no-commit-id", "-r", "--raw", c["sha"]).splitlines():
            meta, path = line.split("\t", 1)
            mode = meta.split()[1]
            if not ALLOWED.match(path):
                problems.append(f"{s}: changes protected path {path}")
            if mode not in ("100644", "000000"):
                problems.append(f"{s}: {path} has file mode {mode}")
        for path in git("diff-tree", "--no-commit-id", "-r", "--name-only", "--diff-filter=AM", c["sha"]).splitlines():
            size = int(git("cat-file", "-s", f"{c['sha']}:{path}"))
            if size > MAX_FILE_BYTES:
                problems.append(f"{s}: {path} is {size} bytes")
    return problems


def cmd_publish(a):
    """Validate the incoming commits, push the working branch, then fast-forward the target when ready."""
    day = dt.date.fromisoformat(a.date)
    known = {t["id"] for t in load_backlog(ROOT / a.backlog)["tasks"]} | (all_task_ids() if a.mode == "schedule" else set())
    start = f"origin/{a.branch}" if ref_exists(f"origin/{a.branch}") else a.base
    tip = git("rev-parse", start)
    if a.bundle_env and os.environ.get(a.bundle_env):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "work.bundle"
            path.write_bytes(base64.b64decode(os.environ[a.bundle_env]))
            git("bundle", "verify", str(path))
            git("fetch", "-q", str(path), "HEAD:refs/incoming/work")
        tip = git("rev-parse", "refs/incoming/work")
        problems = validate(start, tip, known)
        if problems:
            summary("### Rejected\n" + "\n".join(f"- {p}" for p in problems))
            sys.exit(1)
        git("push", "-q", "origin", f"{tip}:refs/heads/{a.branch}")
        summary(f"Pushed {len(task_commits(tip, start))} validated commits to `{a.branch}`.")
    target_ref = f"origin/{a.target}" if ref_exists(f"origin/{a.target}") else "origin/main"
    rows = qualifying(tip, day, known)
    merged = False
    # merge_ready is set on a run's last round after the clean-checkout suite and integration tests pass
    if a.merge_ready == "true" and git("rev-parse", tip) != git("rev-parse", target_ref):
        problems = validate(target_ref, tip, known)
        if problems:
            summary("### Merge refused\n" + "\n".join(f"- {p}" for p in problems))
            sys.exit(1)
        git("push", "-q", "origin", f"{tip}:refs/heads/{a.target}")  # not forced: fast-forward only
        merged = True
    git("fetch", "-q", "origin")
    remote = f"origin/{a.target}"
    landed = qualifying(remote, day, known) if ref_exists(remote) else []
    lines = [f"### {day}: verified on remote `{a.target}`: {len(landed)} qualifying task commits"
             f" ({'merged in this run' if merged else 'not merged in this run'})", "",
             "| Task | Commit | Auckland time | Subject |", "|---|---|---|---|"]
    for c in landed:
        lines.append(f"| {c['ids'][0]} | [{c['sha'][:7]}](https://github.com/{REPO}/commit/{c['sha']})"
                     f" | {c['date'].astimezone(TZ):%H:%M} | {c['subject']} |")
    pending = [c for c in rows if c["sha"] not in {x["sha"] for x in landed}]
    if pending:
        lines.append(f"\n{len(pending)} more on `{a.branch}`, not yet merged.")
    summary("\n".join(lines))


WINDOWS_COMMANDS = r"""git clone https://github.com/Venil-Chand/meeting-notes-ai.git
cd meeting-notes-ai
py -3.12 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -c constraints.txt
ollama pull gemma4:e4b
streamlit run app.py"""


def cmd_report(a):
    """Final report: one row per date from the default branch history, plus release, Windows and limitations."""
    contributions = json.loads(Path(a.contributions).read_text(encoding="utf-8")) if a.contributions else {}
    known = all_task_ids()
    titles = {t["id"]: t["title"] for p in sorted((ROOT / "backlog").glob("*.toml")) for t in load_backlog(p)["tasks"]}
    lines = ["# Final report: automated development, 20 January to 14 February 2027", "",
             f"Release: {a.release_url or 'not created (see below)'}  ", f"Full test suite on `main` at report time: {a.suite or 'not recorded'}  ",
             f"Windows verification (GitHub-hosted Windows runner): {a.windows or 'not recorded'}", "",
             "Qualifying commits are commits on `main` with one task ID, authored on that Auckland date, not merges, "
             "counted once per task. Profile contributions are GitHub's own count for the account on that UTC date "
             "across all public activity, shown separately and not used for the totals.", "",
             "| Date | Features delivered (task IDs) | Qualifying commits | Tests at last commit | Shortfall | Profile contributions |",
             "|---|---|---|---|---|---|"]
    total, details = 0, []
    day = WINDOW[0]
    while day <= WINDOW[1]:
        rows = qualifying(a.rev, day, known)
        total += len(rows)
        tests = "n/a"
        if rows:
            m = re.search(r"^Tests: (.+)$", git("log", "-1", "--format=%b", rows[-1]["sha"]), re.M)
            tests = m.group(1) if m else "not recorded"
        ids = ", ".join(c["ids"][0] for c in rows) or "none"
        lines.append(f"| {day} | {ids} | {len(rows)} | {tests} | {max(0, TARGET - len(rows))} | {contributions.get(str(day), 'n/a')} |")
        if rows:
            details.append(f"- **{day}**: " + "; ".join(f"{c['ids'][0]} {titles.get(c['ids'][0], c['subject'])}" for c in rows))
        day += dt.timedelta(days=1)
    lines += ["", f"**Total qualifying commits: {total}** (target {TARGET * 26}; shortfall {max(0, TARGET * 26 - total)}).", "",
              "## Features by date", "", *details, "", "## Run it on Windows", "", "```powershell", WINDOWS_COMMANDS, "```", "",
              "Then open the address Streamlit prints (usually http://localhost:8501). Full guide: `docs/install-windows.md`.", "",
              "## Known limitations", "",
              "- See `docs/limitations.md` for the app's own limitations, written and evaluated during the project.",
              "- All code was written by a small open-weight model running on a CPU, one task at a time. Each change passed its "
              "acceptance check and the full test suite, but it has not been reviewed by a person.",
              "- Tasks that stayed blocked are listed in the daily run summaries with their reasons."]
    text = "\n".join(lines) + "\n"
    Path(a.out).write_text(text, encoding="utf-8") if a.out else print(text)


def cmd_index(a):
    """Write backlog/README.md from the dated backlog files."""
    files = sorted((ROOT / "backlog").glob("*.toml"))
    days = [load_backlog(f) for f in files]
    main_n = sum(not t["reserve"] for d in days for t in d["tasks"])
    res_n = sum(t["reserve"] for d in days for t in d["tasks"])
    out = ["# Dated backlog", "",
           "One file per date (Pacific/Auckland), 20 January to 14 February 2027. Each task has an ID, an objective, the "
           "expected behaviour, implementation guidance, the files the model may change, explicit dependencies, an "
           "estimated complexity (S small, M medium) and an executable acceptance check that must fail before the change "
           "and pass after it. Main tasks come first; reserve tasks replace blocked work. A run works on the current "
           "Auckland date's main tasks, then unfinished main tasks from earlier dates, then reserves.", "",
           f"**Totals:** {main_n} main tasks and {res_n} reserve tasks across {len(days)} dates.", "",
           "This index is generated by `python automation/ops.py index`; the automation tests check it is in sync.", ""]
    for f, d in zip(files, days):
        day = dt.date.fromisoformat(d["date"])
        out += [f"## {day:%a %d %b %Y} — [{f.name}]({f.name})", "", d["theme"], "",
                "| ID | Task | Size | Depends on | Expected behaviour |", "|---|---|---|---|---|"]
        for t in sorted(d["tasks"], key=lambda t: t["reserve"]):
            tid = t["id"] + (" (reserve)" if t["reserve"] else "")
            text = (t.get("behaviour") or t.get("deliverable", "")).replace("|", "/").replace("\n", " ")
            out.append(f"| {tid} | {t['title']} | {t['complexity']} | {', '.join(t['needs']) or '—'} | {text} |")
        out.append("")
    (ROOT / "backlog" / "README.md").write_text("\n".join(out), encoding="utf-8", newline="\n")
    print(f"{main_n} main, {res_n} reserve")


# ----------------------------------------------------------------------------------------------- README release
# The README's product sections between <!-- release:NAME --> markers are rendered from automation/release.toml:
# the planned state now, and on the final date the state proven by the acceptance checks that passed.
README_BLOCK = re.compile(r"(<!-- release:([\w-]+) -->\n)(.*?)(<!-- /release:\2 -->)", re.S)
VERSION_LINE = re.compile(r"""^__version__\s*=\s*['"]([^'"]+)['"]""", re.M)
STATIC_BADGES = [
    "![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)",
    "![Streamlit 1.68](https://img.shields.io/badge/Streamlit-1.68-FF4B4B?logo=streamlit&logoColor=white)",
    "![Pydantic v2](https://img.shields.io/badge/Pydantic-v2-E92063?logo=pydantic&logoColor=white)",
    "![Ollama: local models](https://img.shields.io/badge/Ollama-local%20models-000000?logo=ollama&logoColor=white)",
    "![Default model: Gemma 4](https://img.shields.io/badge/default%20model-Gemma%204-4285F4?logo=google&logoColor=white)",
    "![Privacy: local-first](https://img.shields.io/badge/privacy-local--first-2E7D32)",
]


def read_version(root=None):
    p = Path(root or ROOT) / "meeting_notes" / "__init__.py"
    m = VERSION_LINE.search(p.read_text(encoding="utf-8")) if p.exists() else None
    return m[1] if m else ""


def load_release(root=None):
    return tomllib.loads((Path(root or ROOT) / "automation" / "release.toml").read_text(encoding="utf-8"))


def readme_blocks(cfg, rel=None, root=None):
    """Markdown for every marked block. rel=None renders the planned state; otherwise rel is a dict with
    'verified' (task IDs whose acceptance checks passed on the release commit), 'released' (bool) and 'url'."""
    root = Path(root or ROOT)
    tasks = {t["id"]: t for f in sorted((root / "backlog").glob("2027-*.toml")) for t in load_backlog(f)["tasks"]}
    ok = (lambda ids: True) if rel is None else (lambda ids: all(i in rel["verified"] for i in ids))
    version, repo = cfg["release_version"], cfg["repository"]
    name = f"version {version}" if rel and rel["released"] else "this snapshot"
    b = {}

    full = [f for f in cfg["feature"] if ok(f["core"] + f["extra"])]
    part = [f for f in cfg["feature"] if f not in full and ok(f["core"])]
    if rel is None:
        b["badge"] = "![Status: in development](https://img.shields.io/badge/status-in%20development-orange)"
        b["status"] = (f"> **Project status ({cfg['status_date']}):** version 1.0 is in development. The features below are "
                       "**planned** and are being implemented and tested one at a time; none is released yet. The "
                       "[Product roadmap](#product-roadmap) shows what each release stage covers.")
    else:
        counts = (f"{len(full)} of {len(cfg['feature'])} features are available and {len(part)} partly available. A feature "
                  "is marked available only when the acceptance checks of its tasks passed on the release commit.")
        if rel["released"]:
            b["badge"] = f"[![Release {version}](https://img.shields.io/badge/release-{version}-2E7D32)]({rel['url']})"
            b["status"] = (f"> **Version {version}, released {cfg['release_date']}.** {counts} Every feature was added as a "
                           f"separate tested commit; see the [release notes]({rel['url']}) and the "
                           "[Development Guide](docs/development.md).")
        else:
            b["badge"] = "![Status: development snapshot](https://img.shields.io/badge/status-development%20snapshot-orange)"
            b["status"] = (f"> **Development snapshot, {cfg['release_date']}.** Version {version} was not released because "
                           f"its release tasks did not all pass. {counts} See the [Development Guide](docs/development.md).")

    b["badges"] = "\n".join([b.pop("badge"), *STATIC_BADGES])  # one block: a comment between badges would split the row

    rows = ["| Feature | Description | Status |", "|---|---|---|"]
    for f in cfg["feature"]:
        status = (f.get("planned_status", "Planned (1.0)") if rel is None else
                  "Available" if f in full else "Partly available" if f in part else f"Not included in {name}")
        rows.append(f"| {f['name']} | {f['text']} | {status} |")
    b["features"] = "\n".join(rows)
    if rel is not None and part:
        b["features"] += "\n\nNot yet included in the partly available features:\n\n" + "\n".join(
            f"- **{f['name']}:** " + "; ".join(tasks[i]["title"] for i in f["extra"] if i not in rel["verified"])
            for f in part)

    if rel is None:
        b["screenshots"] = "## Screenshots\n\nScreenshots will be added when the user interface is released."
    else:  # placeholder removed at release; the section stays only when screenshots exist
        shots = sorted(p for p in (root / "docs" / "images").glob("*") if p.suffix.lower() in (".png", ".jpg", ".gif"))
        b["screenshots"] = ("## Screenshots\n\n" + "\n\n".join(f"![{p.stem.replace('-', ' ')}]({p.relative_to(root).as_posix()})"
                                                                for p in shots)) if shots else ""

    b["arch"] = "The planned processing pipeline:" if rel is None else "The processing pipeline:"
    def exists(n):
        return any((root / "meeting_notes").glob(f"{n}.py")) if rel is not None else True
    mods = ["| Modules | Responsibility |", "|---|---|"]
    for m in cfg["module"]:
        names = [n for n in m["names"] if exists(n)]
        if names:
            mods.append(f"| {', '.join(f'`{n}`' for n in names)} | {m['text']} |")
    guides = [g for g in cfg["guide"] if rel is not None and (root / g["path"]).exists() and ok(g["tasks"])]
    if rel is None:
        b["modules"] = ("Planned module layout of the `meeting_notes` package:\n\n" + "\n".join(mods)
                        + "\n\nEvaluation cases and scoring will live in `evaluation/`, and user guides in `docs/`.")
    else:
        evaluation = next(f for f in cfg["feature"] if f["name"] == "Evaluation")
        where = (["evaluation cases and scoring are in `evaluation/`"] if ok(evaluation["core"]) else []) + (
            ["user guides are in `docs/`"] if guides else [])
        table = ("Module layout of the `meeting_notes` package:\n\n" + "\n".join(mods)) if len(mods) > 2 else ""
        tail = ("; ".join(where).capitalize() + ".") if where else ""
        b["modules"] = "\n\n".join(x for x in (table, tail) if x)

    guide_line = ("\n\nStep-by-step guides: " + ", ".join(f"[{g['title']}]({g['path']})" for g in guides) + ".") if guides else ""
    if rel is None:
        b["install"] = "These steps apply once the application code is available on `main`."
    elif rel["released"]:
        b["install"] = (f"Version {version} is available from the [release page]({rel['url']}) ([source code, zip]"
                        f"(https://github.com/{repo}/archive/refs/tags/v{version}.zip)). The steps below install the latest "
                        f"code from `main`; to install exactly this version, add `--branch v{version}` to `git clone`." + guide_line)
    else:
        b["install"] = f"There is no {version} release yet; the steps below install the latest development snapshot from `main`." + guide_line

    fake = ("To explore the interface without a model, set the environment variable `MEETING_NOTES_FAKE_MODEL=1` before "
            "starting the app; a deterministic fake model then answers instead.")
    api = ("```python\nfrom meeting_notes import OllamaClient, action_items_to_csv, generate_notes, notes_to_markdown\n\n"
           "transcript = open(\"meeting.txt\", encoding=\"utf-8\").read()\n"
           "notes = generate_notes(transcript, OllamaClient(), \"gemma4:e4b\")\nprint(notes_to_markdown(notes))\n"
           "print(action_items_to_csv(notes.action_items))\n```")
    if rel is None:
        b["usage"] = fake + "\n\nThe package will also offer a small Python interface (planned for 1.0):\n\n" + api
    else:
        b["usage"] = "\n\n".join(([fake] if ok(cfg["usage"]["fake_model"]) else []) +
                                 ([f"The package also offers a small Python interface:\n\n{api}"] if ok(cfg["usage"]["python_api"]) else []))

    now = [p["text"] for p in cfg["privacy"] if not p["tasks"] or (rel is not None and ok(p["tasks"]))]
    later = [p["text"] for p in cfg["privacy"] if p["text"] not in now]
    bullets = lambda items: "\n".join(f"- {t}" for t in items)
    head = "**In place now**" if rel is None else f"**In place in {name}**"
    b["privacy"] = f"{head}\n\n{bullets(now)}" + (
        f"\n\n{'**Planned for 1.0**' if rel is None else '**Not yet implemented**'}\n\n{bullets(later)}" if later else "")

    if rel is None:
        b["roadmap"] = ("All stages below lead to version 1.0 and are planned.\n\n| Stage | Scope |\n|---|---|\n"
                        + "\n".join(f"| {s['name']} | {s['scope']} |" for s in cfg["stage"]))
    else:
        lines = [f"Status of each stage in {name}:", "", "| Stage | Scope | Status |", "|---|---|---|"]
        for s in cfg["stage"]:
            ids = [t["id"] for t in tasks.values() if t["date"] in s["dates"] and not t["reserve"]]
            n = sum(i in rel["verified"] for i in ids)
            lines.append(f"| {s['name']} | {s['scope']} | " + ("Done" if n == len(ids) else
                         f"Partly done ({n} of {len(ids)} tasks)" if n else "Not started") + " |")
        b["roadmap"] = "\n".join(lines)
    b["roadmap"] += "\n\nPlans after 1.0 will be decided from user feedback."

    feat = {f["name"]: f for f in cfg["feature"]}
    editing, export = ok(feat["Editing"]["core"]), ok(feat["Export"]["core"])
    steps = ["Choose **Paste**, **Upload a file** or **Try a sample**, and confirm the transcript.",
             "Pick a model in the sidebar and select **Generate notes**.",
             "Review the results and any warnings" + (", and correct anything that needs it." if editing else ".")]
    if export:
        steps.append("Download the notes as Markdown or the action items as CSV.")
    b["steps"] = "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1))
    b["example-note"] = (
        "The single action item owned by Priya and due Friday, the empty *Decisions* section and the open redesign "
        "question are the results the project's acceptance tests require. The summary wording varies between models. "
        "When the transcript is available, the CSV can also include a *Quote found* column."
        + ("" if export else f" Markdown and CSV export are not included in {name}, so these files show the planned format."))

    b["prs"] = ("- **Pull requests are paused** until version 1.0 is released, because `main` is updated by the project's "
                "development workflow during this phase. To propose a change, open an issue that describes the behaviour "
                "and how to check it." if rel is None else
                "- **Pull requests are welcome.** For larger changes, open an issue first to agree on the behaviour, and "
                "make sure `python -m pytest` passes before you submit.")
    return b


def render_readme(text, blocks):
    def sub(m):
        if m[2] not in blocks:
            sys.exit(f"README block {m[2]!r} has no renderer")
        body = blocks[m[2]]
        return m[1] + (body + "\n" if body else "") + m[4]
    return README_BLOCK.sub(sub, text)


def heading_anchors(md):
    text = re.sub(r"```.*?```", "", md, flags=re.S)
    return {re.sub(r"[^\w\- ]", "", h.strip().lower()).replace(" ", "-") for h in re.findall(r"^#{1,6} (.+)$", text, flags=re.M)}


def link_problems(paths, root=None):
    """Broken relative links and anchors in Markdown files (external links are reported separately)."""
    root, problems = Path(root or ROOT), []
    for path in paths:
        md = (root / path).read_text(encoding="utf-8")
        for link in re.findall(r"\]\(([^)\s]+)\)", re.sub(r"```.*?```", "", md, flags=re.S)):
            if re.match(r"[a-z]+:", link):
                continue
            target, _, anchor = link.partition("#")
            dest = ((root / path).parent / target) if target else root / path
            if not dest.exists():
                problems.append(f"{path}: {link} (missing file)")
            elif anchor and dest.suffix == ".md" and anchor not in heading_anchors(dest.read_text(encoding="utf-8")):
                problems.append(f"{path}: {link} (missing heading)")
    return problems


def external_links(paths, root=None):
    import urllib.request
    root, bad = Path(root or ROOT), []
    links = {l for p in paths for l in re.findall(r"\]\((https?://[^)\s]+)\)", (root / p).read_text(encoding="utf-8"))}
    for url in sorted(links):
        try:
            req = urllib.request.Request(url, method="GET", headers={"User-Agent": "meeting-notes-ai-release-check"})
            with urllib.request.urlopen(req, timeout=20) as r:
                if r.status >= 400:
                    bad.append(f"{url} ({r.status})")
        except Exception as e:  # noqa: BLE001 - reported, not fatal: external sites can be briefly down
            bad.append(f"{url} ({e})")
    return bad


def cmd_readme(a):
    """Render the README's marked blocks: planned state by default, release state with --results."""
    cfg = load_release()
    rel = None
    if a.results:
        results = json.loads(Path(a.results).read_text(encoding="utf-8") or "{}")
        rel = {"verified": {t for t, r in results.items() if r == "passed"}, "released": a.released == "true", "url": a.url}
    readme = ROOT / "README.md"
    readme.write_bytes(render_readme(readme.read_text(encoding="utf-8"), readme_blocks(cfg, rel)).encode("utf-8"))
    docs = ["README.md"] + sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "docs").glob("*.md"))
    problems = link_problems(docs)
    lines = ["### README for the release" if rel else "### README (planned state)"]
    if rel:
        b = readme_blocks(cfg, rel)
        lines += ["", b["status"], "", b["features"], "", "Broken documentation links: " + (", ".join(problems) or "none") + "."]
        if a.check_external:
            ext = external_links(docs)
            lines.append("External links not reachable (not blocking): " + (", ".join(ext) or "none") + ".")
    summary("\n".join(lines))
    print("\n".join(lines))  # in the log too, so the result can be checked through the API
    readme_problems = [p for p in problems if p.startswith("README.md:")]
    if readme_problems:
        sys.exit("The README has broken links, so it must not be published: " + "; ".join(readme_problems))


def main(argv=None):
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("gate")
    g.add_argument("--mode", choices=["schedule", "rehearsal"], required=True)
    g.add_argument("--backlog", default="")
    g.add_argument("--branch", default="")
    g.add_argument("--windows", default="false")
    g.add_argument("--final", default="false")
    g.add_argument("--closed", default="false", help="true when this run already merged the previous date's work")
    v = sub.add_parser("verify")
    for s in (v,):
        s.add_argument("--mode", required=True)
        s.add_argument("--date", required=True)
        s.add_argument("--backlog", required=True)
    b = sub.add_parser("bundle")
    b.add_argument("--since", required=True)
    pub = sub.add_parser("publish")
    for k in ("mode", "date", "backlog", "branch", "target", "base", "merge-ready"):
        pub.add_argument(f"--{k}", required=True)
    pub.add_argument("--bundle-env", default="BUNDLE")
    r = sub.add_parser("report")
    r.add_argument("--rev", default="origin/main")
    r.add_argument("--out", default="")
    for k in ("contributions", "release-url", "suite", "windows"):
        r.add_argument(f"--{k}", default="")
    sub.add_parser("index")
    rd = sub.add_parser("readme")
    rd.add_argument("--results", default="", help="JSON from agent.py --release-checks; omit for the planned state")
    rd.add_argument("--released", default="false")
    rd.add_argument("--url", default="")
    rd.add_argument("--check-external", action="store_true")
    sub.add_parser("version")
    a = p.parse_args(argv)
    {"gate": cmd_gate, "verify": cmd_verify, "bundle": cmd_bundle, "publish": cmd_publish, "report": cmd_report,
     "index": cmd_index, "readme": cmd_readme, "version": lambda _: print(read_version())}[a.cmd](a)


if __name__ == "__main__":
    main()
