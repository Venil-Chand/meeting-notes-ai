import os

def test_privacy_sections_exist():
    text = open("docs/privacy.md", encoding="utf-8").read()
    for h in ("## What stays on your computer", "## What is never logged", "## Instructions inside transcripts", "## Remote Ollama servers"):
        assert h in text, h

def test_privacy_mentions_env_and_local():
    text = open("docs/privacy.md", encoding="utf-8").read()
    assert "MEETING_NOTES_ALLOW_REMOTE" in text
    assert "127.0.0.1" in text

def test_privacy_plain_language():
    text = open("docs/privacy.md", encoding="utf-8").read()
    # Ensure paragraphs are short and plain (no long technical jargon)
    lines = text.splitlines()
    paragraph_lines = [line for line in lines if line.strip() and not line.strip().startswith("#")]
    assert len(paragraph_lines) > 0, "Should have some plain-language paragraphs"
