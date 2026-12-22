import os
from streamlit.testing.v1 import AppTest
from meeting_notes.ui_input import read_upload


class FakeFile:
    def __init__(self, data):
        self.data = data
    
    def getvalue(self):
        return self.data


def test_read_upload_decodes_utf8():
    assert read_upload(FakeFile("Alex: Hi\r\nPriya: Hello".encode())) == "Alex: Hi\nPriya: Hello"


def test_read_upload_raises_on_bad_bytes():
    try:
        read_upload(FakeFile(b"\xff\xfe"))
        raise AssertionError("bad bytes must raise ValueError")
    except ValueError as e:
        assert "UTF-8" in str(e)


def test_app_upload_option_no_error():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    [r for r in at.radio if r.label == "Transcript source"][0].set_value("Upload a file").run()
    assert not (errors := [e.message for e in at.exception]), errors
    up = at.get("file_uploader")
    assert len(up) == 1 and up[0].proto.label == "Upload a UTF-8 .txt file"
