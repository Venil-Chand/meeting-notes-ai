import re

def test_install_windows_heading_and_commands():
    text = open("docs/install-windows.md", encoding="utf-8").read()
    for h in ('# Install on Windows', "## What you need", "## Set it up", "## Start it again later"):
        assert h in text.splitlines(), f"the heading {h!r} must stand on a line of its own; the page has {[l for l in text.splitlines() if l.startswith('#')]}"
    code = [line.strip() for block in re.findall(r"```powershell\n(.*?)```", text, re.S) for line in block.splitlines()]
    for cmd in ('git clone https://github.com/Venil-Chand/meeting-notes-ai.git', 'cd meeting-notes-ai', 'py -3.12 -m venv .venv', 'Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass', '.venv\\Scripts\\Activate.ps1', 'python -m pip install -r requirements.txt -c constraints.txt', 'ollama pull gemma4:e4b', 'streamlit run app.py'):
        assert cmd in code, f"this command must stand on a line of its own in a ```powershell block: {cmd}"

def test_install_windows_facts():
    text = open("docs/install-windows.md", encoding="utf-8").read()
    for fact in ("https://ollama.com/download", "http://127.0.0.1:8501", "Ctrl+C", "Gemma 4"):
        assert fact in text, f"the page does not say: {fact}"
