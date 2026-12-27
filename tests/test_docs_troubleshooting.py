def test_t0213_04():
    text = open("docs/troubleshooting.md", encoding="utf-8").read()
    for h in ("## Ollama is not running", "## The model is not installed", "## Generation is slow or times out", "## The file is not UTF-8",
              "## PowerShell will not run the activate script"):
        assert h in text.splitlines(), f"the heading {h!r} must stand on a line of its own; the page has {[l for l in text.splitlines() if l.startswith('#')]}"
    assert "ollama serve" in text and "ollama pull" in text and "Set-ExecutionPolicy" in text
    for message in ("The app cannot reach Ollama.", "Model gemma4:e4b is not installed.", "The model did not answer in time.", "This file is not UTF-8 text.", "Timeout (seconds)", "-Scope Process"):
        assert message in text, f"the page does not show: {message}"
    assert "CurrentUser" not in text, "the PowerShell setting must apply only to the open window, with -Scope Process"
