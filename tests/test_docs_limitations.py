from pathlib import Path

def test_limitations_document_exists():
    """Ensure the limitations document exists and is readable."""
    path = Path("docs/limitations.md")
    assert path.exists(), "The file docs/limitations.md must exist"
    text = path.read_text(encoding="utf-8")
    assert len(text) > 0, "The file must not be empty"

def test_limitations_headings_and_content():
    """Check that all required headings are present and content meets criteria."""
    text = open("docs/limitations.md", encoding="utf-8").read()
    
    # Check headings
    for h in ("# Known limitations", "## Model size and speed", "## Languages", 
               "## Relative dates", "## Long meetings", "## Speaker labels", "## Evidence checks"):
        assert h in text.splitlines(), f"the heading {h!r} must stand on a line of its own; the page has {[l for l in text.splitlines() if l.startswith('#')]}"
    
    # Check specific content
    assert "English" in text and "next Friday" in text
    
    # Check word count
    assert len(text.split()) >= 250, f"the page has {len(text.split())} words; at least 250 are needed"
    
    # Check forbidden content
    assert "cloud" not in text.lower(), "the app works with local models only; do not advise a cloud service"
    assert "this tip" not in text.lower(), "write each tip as direct advice and do not explain that it is a tip"

def test_limitations_paragraph_structure():
    """Verify that each section has the expected structure."""
    text = open("docs/limitations.md", encoding="utf-8").read()
    
    # Check that tips are present as direct advice
    assert "Tip: read the notes before you share them." in text
    assert "Tip: check notes in another language line by line." in text
    assert "Tip: write the date into the Deadline field yourself." in text
    assert "Tip: split a very long meeting by its topics." in text
    assert "Tip: add the names before you generate the notes." in text
    assert "Tip: read the quote below each note." in text
    
    # Check that we have at least 2 sentences after title
    lines = text.splitlines()
    intro_lines = [l for l in lines if l.strip() and not l.startswith('#')]
    assert len(intro_lines) >= 2, "After the title there should be at least two sentences"
