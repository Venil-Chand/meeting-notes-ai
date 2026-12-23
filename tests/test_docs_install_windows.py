

def test_install_windows_guide_exists_and_contains_commands():
    text = open("docs/install-windows.md", encoding="utf-8").read()
    for cmd in (
        "git clone https://github.com/Venil-Chand/meeting-notes-ai.git",
        "cd meeting-notes-ai",
        "py -3.12 -m venv .venv",
        "Set-ExecutionPolicy -Scope Process",
        ".venv\\Scripts\\Activate.ps1",
        "python -m pip install -r requirements.txt -c constraints.txt",
        "ollama pull gemma4:e4b",
        "streamlit run app.py"
    ):
        assert cmd in text, cmd
    assert "# Install on Windows" in text and "1." in text


def test_install_windows_guide_has_correct_title():
    text = open("docs/install-windows.md", encoding="utf-8").read()
    assert "# Install on Windows" in text


def test_install_windows_guide_has_numbered_steps():
    text = open("docs/install-windows.md", encoding="utf-8").read()
    assert "1." in text
