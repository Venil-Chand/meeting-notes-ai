
def test_setup_macos_linux_commands_exist():
    text = open("docs/setup-macos-linux.md", encoding="utf-8").read()
    for cmd in (
        "python3 -m venv .venv",
        "source .venv/bin/activate",
        "python -m pip install -r requirements.txt -c constraints.txt",
        "ollama pull gemma4:e4b",
        "streamlit run app.py"
    ):
        assert cmd in text, f"Command not found in docs: {cmd}"
