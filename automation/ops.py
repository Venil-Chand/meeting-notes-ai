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
    if a.mode == "schedule":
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
        windows = day >= WINDOW[1] - dt.timedelta(days=1)  # Windows verification on the last two dates
        last_run = dt.datetime.now(dt.timezone.utc).hour >= 8  # the 21:17 Auckland run
        final = day == WINDOW[1] and (last_run or landed >= TARGET)
    else:
        windows, final = a.windows == "true", a.final == "true"
    cap = day_cap(day)
    outputs(go="true", date=day, backlog=backlog, branch=branch, target=target, base=base, start=start,
            landed=landed, on_branch=on_branch, cap=cap, need_model="true" if on_branch < cap else "false",
            # a pending merge still needs Ollama for the real-model integration tests
            need_ollama="true" if on_branch < cap or landed < on_branch else "false",
            windows=str(windows).lower(), final=str(final).lower())
    summary(f"Auckland date {day}: {landed} task commits landed on `{target}`, {on_branch} on `{branch}`; target {TARGET}.")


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


def main(argv=None):
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("gate")
    g.add_argument("--mode", choices=["schedule", "rehearsal"], required=True)
    g.add_argument("--backlog", default="")
    g.add_argument("--branch", default="")
    g.add_argument("--windows", default="false")
    g.add_argument("--final", default="false")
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
    a = p.parse_args(argv)
    {"gate": cmd_gate, "verify": cmd_verify, "bundle": cmd_bundle, "publish": cmd_publish, "report": cmd_report,
     "index": cmd_index}[a.cmd](a)


if __name__ == "__main__":
    main()
