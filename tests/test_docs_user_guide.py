

def test_user_guide_content():
    text = open("docs/user-guide.md", encoding="utf-8").read()
    for h in ("# User guide", "## Bring in a transcript", "## Generate notes", "## Edit the notes", "## Download"):
        assert h in text, h
    for word in ("Unassigned", "Not specified", "Markdown", "CSV", "UTF-8", "sample"):
        assert word in text, word
    for label in ("Try a sample", "Use this transcript", "Generate notes", "Download notes (Markdown)", "Download action items (CSV)"):
        assert label in text, label


def test_user_guide_format():
    text = open("docs/user-guide.md", encoding="utf-8").read()
    lines = text.splitlines()
    assert any("- **Paste**" in line for line in lines), "Paste choice not found in list"
    assert any("- **Upload a file**" in line for line in lines), "Upload a file choice not found in list"
    assert any("- **Try a sample**" in line for line in lines), "Try a sample choice not found in list"


def test_user_guide_no_extra_sections():
    text = open("docs/user-guide.md", encoding="utf-8").read()
    sections = [h.strip() for h in text.split("\n") if h.startswith("#")]
    assert sections == ["# User guide", "## Bring in a transcript", "## Generate notes", "## Edit the notes", "## Download"], f"Unexpected sections: {sections}"
