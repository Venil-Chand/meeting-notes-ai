import subprocess
import sys

def test_main_module_prints_streamlit_command():
    out = subprocess.run([sys.executable, "-m", "meeting_notes"], capture_output=True, text=True)
    assert out.returncode == 0 and "streamlit run app.py" in out.stdout


def test_main_module_exits_with_zero():
    out = subprocess.run([sys.executable, "-m", "meeting_notes"], capture_output=True, text=True)
    assert out.returncode == 0
