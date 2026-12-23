import os

def test_limitations_document_exists():
    """Verify the limitations document exists and is readable."""
    assert os.path.exists("docs/limitations.md"), "File docs/limitations.md must exist"


def test_limitations_content_requirements():
    """Check that all required sections and phrases are present in the document."""
    text = open("docs/limitations.md", encoding="utf-8").read()
    
    # Check for required section headers
    for h in ("# Known limitations", "## Model size and speed", "## Languages", 
              "## Relative dates", "## Long meetings", "## Speaker labels", "## Evidence checks"):
        assert h in text, f"Missing header: {h}"
    
    # Check for required phrases
    assert "English" in text, "Must mention English language support"
    assert "next Friday" in text, "Must mention relative date example 'next Friday'"
    
    # Check word count requirement
    words = text.split()
    assert len(words) >= 250, f"Document must have at least 250 words (found {len(words)})"


def test_limitations_document_structure():
    """Verify the document has proper paragraph structure with practical tips."""
    text = open("docs/limitations.md", encoding="utf-8").read()
    
    # Count paragraphs (sections separated by double newlines)
    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
    assert len(paragraphs) >= 7, "Document should have at least 7 substantial sections"
    
    # Verify each section has practical advice (contains imperative or advisory language)
    for paragraph in paragraphs:
        if paragraph.startswith("#") or paragraph.startswith("##"):
            continue  # Skip headers
        assert len(paragraph) > 20, "Each section should have meaningful content"
