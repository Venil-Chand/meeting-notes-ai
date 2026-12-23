from meeting_notes.ui_sidebar import help_links


def test_help_links_contains_all_pages():
    md = help_links()
    for page in ("user-guide.md", "troubleshooting.md", "privacy.md"):
        assert f"https://github.com/Venil-Chand/meeting-notes-ai/blob/main/docs/{page}" in md


def test_help_links_format():
    md = help_links()
    assert "### Help" in md
    assert "[user-guide.md]" in md
    assert "[troubleshooting.md]" in md
    assert "[privacy.md]" in md


def test_help_links_no_extra_text(monkeypatch):
    monkeypatch.setenv("MEETING_NOTES_FAKE_MODEL", "1")
    from meeting_notes.ui_sidebar import help_links as hl
    md = hl()
    # Ensure no model selection or timeout text is present
    assert "Ollama model" not in md
    assert "Timeout" not in md
