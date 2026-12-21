import os
from streamlit.testing.v1 import AppTest

from meeting_notes.ui_input import read_upload


class FakeFile:
    def __init__(self, data):
        self.data = data
    
    def getvalue(self):
        return self.data


def test_read_upload_valid_utf8():
    """Test that valid UTF-8 text is decoded correctly."""
    result = read_upload(FakeFile("Alex: Hi\r\nPriya: Hello".encode()))
    assert result == "Alex: Hi\nPriya: Hello"


def test_read_upload_invalid_utf8():
    """Test that non-UTF-8 bytes raise ValueError with 'UTF-8' in message."""
    try:
        read_upload(FakeFile(b"\xff\xfe"))
        assert False, "Should have raised ValueError"
    except ValueError as e:
        assert "UTF-8" in str(e)


def test_app_upload_ui():
    """Test the UI for file upload option."""
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    [r for r in at.radio if r.label == "Transcript source"][0].set_value("Upload a file").run()
    assert not (errors := [e.message for e in at.exception]), errors
    up = at.get("file_uploader")
    assert len(up) == 1 and up[0].proto.label == "Upload a UTF-8 .txt file"


def test_read_upload_empty_file():
    """Test that empty file raises ValueError."""
    try:
        read_upload(FakeFile(b""))
        assert False, "Should have raised ValueError for empty file"
    except ValueError as e:
        assert "Paste or upload a transcript first" in str(e)
