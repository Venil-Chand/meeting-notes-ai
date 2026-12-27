import subprocess
import sys

def test_main_module_output():
    out = subprocess.run([sys.executable, "-m", "meeting_notes"], capture_output=True, text=True)
    assert out.returncode == 0 and "streamlit run app.py" in out.stdout, out


def test_main_module_exit_code():
    out = subprocess.run([sys.executable, "-m", "meeting_notes"], capture_output=True, text=True)
    assert out.returncode == 0, f"Expected exit code 0, got {out.returncode}"


def test_main_module_stdout_content():
    out = subprocess.run([sys.executable, "-m", "meeting_notes"], capture_output=True, text=True)
    assert "streamlit run app.py" in out.stdout, f"Expected 'streamlit run app.py' in stdout, got: {out.stdout}"
