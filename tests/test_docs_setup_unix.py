import re

def test_macos_linux_setup_guide():
    text = open("docs/setup-macos-linux.md", encoding="utf-8").read()
    
    headings = ('# Set up on macOS and Linux', "## What you need", "## Set it up", "## Start it again later")
    for h in headings:
        assert h in text.splitlines(), f"the heading {h!r} must stand on a line of its own; the page has {[l for l in text.splitlines() if l.startswith('#')]}"
    
    code = [line.strip() for block in re.findall(r"```bash\n(.*?)```", text, re.S) for line in block.splitlines()]
    commands = (
        'git clone https://github.com/Venil-Chand/meeting-notes-ai.git',
        'cd meeting-notes-ai',
        'python3 -m venv .venv',
        'source .venv/bin/activate',
        'python -m pip install -r requirements.txt -c constraints.txt',
        'ollama pull gemma4:e4b',
        'streamlit run app.py'
    )
    for cmd in commands:
        assert cmd in code, f"this command must stand on a line of its own in a ```bash block: {cmd}"
    
    facts = ("https://ollama.com/download", "http://127.0.0.1:8501", "Ctrl+C", "Gemma 4")
    for fact in facts:
        assert fact in text, f"the page does not say: {fact}"
