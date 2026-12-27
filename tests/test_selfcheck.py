import os
import subprocess
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading


def test_selfcheck_prints_python_version():
    env = {**os.environ}
    p = subprocess.run(
        [sys.executable, "-m", "meeting_notes.selfcheck"],
        capture_output=True, text=True, env=env, timeout=120
    )
    assert p.returncode == 0
    assert "Python 3." in p.stdout


def test_selfcheck_prints_package_versions():
    env = {**os.environ}
    p = subprocess.run(
        [sys.executable, "-m", "meeting_notes.selfcheck"],
        capture_output=True, text=True, env=env, timeout=120
    )
    assert p.returncode == 0
    assert "streamlit" in p.stdout
    assert "pydantic" in p.stdout


def test_selfcheck_with_fake_ollama():
    class Ollama(BaseHTTPRequestHandler):
        def do_GET(self):
            body = b'{"models": [{"name": "gemma4:e4b"}]}'
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Ollama)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}"
    env = {**os.environ, "MEETING_NOTES_OLLAMA_URL": url}
    p = subprocess.run(
        [sys.executable, "-m", "meeting_notes.selfcheck"],
        capture_output=True, text=True, env=env, timeout=120
    )
    server.shutdown()
    assert p.returncode == 0
    assert "Ollama: reachable, models installed: 1" in p.stdout
