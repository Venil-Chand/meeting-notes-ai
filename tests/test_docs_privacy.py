
def test_privacy_documentation():
    text = open("docs/privacy.md", encoding="utf-8").read()
    for h in ("# Privacy", "## What stays on your computer", "## What is never logged", "## Instructions inside transcripts", "## Remote Ollama servers"):
        assert h in text.splitlines(), f"the heading {h!r} must stand on a line of its own; the page has {[l for l in text.splitlines() if l.startswith('#')]}"
    for fact in ("MEETING_NOTES_ALLOW_REMOTE", "127.0.0.1", "number of characters", "download"):
        assert fact in text, f"the page does not say: {fact}"
    assert "browser's memory" not in text, "the transcript is in the memory of the app, not of the browser"

def test_privacy_documentation_no_extra_facts(monkeypatch):
    monkeypatch.setenv("MEETING_NOTES_FAKE_MODEL", "1")
    from meeting_notes.ui_input import set_transcript
    from meeting_notes.pipeline import generate_notes
    from meeting_notes.models import MeetingNotes
    
    # Ensure the privacy doc doesn't mention things it shouldn't
    text = open("docs/privacy.md", encoding="utf-8").read()
    
    # Check that we don't have extra facts beyond what is specified
    assert "browser's memory" not in text
    assert "local file system" not in text.lower() or "writes no file" in text
    
def test_privacy_documentation_structure(monkeypatch):
    monkeypatch.setenv("MEETING_NOTES_FAKE_MODEL", "1")
    
    text = open("docs/privacy.md", encoding="utf-8").read()
    lines = text.splitlines()
    
    # Check that headings are on their own lines
    heading_indices = [i for i, line in enumerate(lines) if line.startswith('#')]
    assert len(heading_indices) >= 5
    
    # Verify the specific headings exist and are standalone
    expected_headings = ["# Privacy", "## What stays on your computer", "## What is never logged", "## Instructions inside transcripts", "## Remote Ollama servers"]
    for heading in expected_headings:
        assert any(heading == line.strip() for line in lines), f"Heading {heading!r} not found as standalone line"
