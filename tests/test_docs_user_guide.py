

def test_user_guide_headings():
    text = open("docs/user-guide.md", encoding="utf-8").read()
    lines = text.splitlines()
    for h in ("# User guide", "## Bring in a transcript", "## Generate notes", "## Edit the notes", "## Download"):
        assert h in lines, f"the heading {h!r} must stand on a line of its own; the page has {[l for l in lines if l.startswith('#')]}"


def test_user_guide_words():
    text = open("docs/user-guide.md", encoding="utf-8").read()
    for word in ("Unassigned", "Not specified", "Markdown", "CSV", "UTF-8", "sample"):
        assert word in text, f"the page does not explain: {word}"


def test_user_guide_labels():
    text = open("docs/user-guide.md", encoding="utf-8").read()
    for label in ("Paste", "Upload a file", "Try a sample", "Use this transcript", "Use this sample", "Generate notes", "Edit and download", "Add action item", "Undo delete", "Reset to generated notes", "Download", "Download notes (Markdown)", "Download action items (CSV)"):
        assert f"**{label}**" in text, f"write this name from the app in bold: **{label}**"


def test_user_guide_sentences():
    text = open("docs/user-guide.md", encoding="utf-8").read()
    lines = text.splitlines()
    for line in lines:
        words = line.lstrip("-*0123456789. ")
        if words and not line.startswith(("#", "|")):
            assert words[0].isupper() and line.rstrip()[-1] in ".:!?", f"write complete sentences, one paragraph on one line, with a capital letter first and a full stop at the end: {line}"
