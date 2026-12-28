
def test_reporting_problems_heading():
    text = open("docs/reporting-problems.md", encoding="utf-8").read()
    lines = text.splitlines()
    for h in ("# Report a problem", "## What to include", "## How to collect it", "## What never to include"):
        assert h in lines, f"the heading {h!r} must stand on a line of its own; the page has {[l for l in lines if l.startswith('#')]}"

def test_reporting_problems_content():
    text = open("docs/reporting-problems.md", encoding="utf-8").read()
    for fact in ("python -m meeting_notes.selfcheck", "https://github.com/Venil-Chand/meeting-notes-ai/issues", "real", "invented"):
        assert fact in text, f"the page does not say: {fact}"
    assert "transcript" in text.lower()

def test_index_links_reporting_problems():
    index_text = open("docs/index.md", encoding="utf-8").read()
    assert "(reporting-problems.md)" in index_text, "docs/index.md needs a line with the link (reporting-problems.md)"
