

def test_limitations_heading_order():
    text = open("docs/limitations.md", encoding="utf-8").read()
    lines = text.splitlines()
    headings = [
        "# Known limitations",
        "## Model size and speed",
        "## Languages",
        "## Relative dates",
        "## Long meetings",
        "## Speaker labels",
        "## Evidence checks",
    ]
    found = []
    for line in lines:
        if line.strip() in headings:
            found.append(line.strip())
    assert found == headings, f"headings not in order or missing; got {found}"


def test_limitations_content():
    text = open("docs/limitations.md", encoding="utf-8").read()
    assert "English" in text
    assert "next Friday" in text
    assert len(text.split()) >= 250, f"the page has {len(text.split())} words; at least 250 are needed"
    assert "cloud" not in text.lower(), "the app works with local models only; do not advise a cloud service"
    assert "this tip" not in text.lower(), "write each tip as direct advice and do not explain that it is a tip"


def test_limitations_paragraph_structure():
    text = open("docs/limitations.md", encoding="utf-8").read()
    headings = [
        "## Model size and speed",
        "## Languages",
        "## Relative dates",
        "## Long meetings",
        "## Speaker labels",
        "## Evidence checks",
    ]
    for heading in headings:
        lines = text.splitlines()
        idx = next((i for i, line in enumerate(lines) if line.strip() == heading), None)
        assert idx is not None, f"heading {heading!r} not found"
        # Check that the paragraph after the heading has at least 4 sentences (approximated by periods)
        start = idx + 1
        end = next((i for i in range(start, len(lines)) if lines[i].strip() and lines[i].startswith("##")), None)
        if end is None:
            end = len(lines)
        paragraph = " ".join([lines[i] for i in range(start, end)])
        sentences = [s.strip() for s in paragraph.split(".") if s.strip()]
        assert len(sentences) >= 4, f"paragraph under {heading!r} has fewer than 4 sentences: {sentences}"
