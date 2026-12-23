

def test_troubleshooting_sections():
    text = open("docs/troubleshooting.md", encoding="utf-8").read()
    for h in ("## Ollama is not running", "## The model is not installed", "## Generation is slow or times out", "## The file is not UTF-8",
              "## PowerShell will not run the activate script"):
        assert h in text, h


def test_troubleshooting_commands():
    text = open("docs/troubleshooting.md", encoding="utf-8").read()
    assert "ollama serve" in text
    assert "ollama pull" in text
    assert "Set-ExecutionPolicy" in text


def test_slow_generation_fixes():
    text = open("docs/troubleshooting.md", encoding="utf-8").read()
    assert "Timeout (seconds)" in text
    assert "Ollama model" in text


def test_utf8_fix_details():
    text = open("docs/troubleshooting.md", encoding="utf-8").read()
    assert "Notepad" in text
    assert "Save As" in text
    assert "UTF-8" in text
