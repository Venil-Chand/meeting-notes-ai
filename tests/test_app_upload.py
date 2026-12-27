import os
from streamlit.testing.v1 import AppTest

from meeting_notes.ui_input import read_upload


class F:
    def __init__(self, data):
        self.data = data

    def getvalue(self):
        return self.data


def test_read_upload_normalizes_line_endings():
    assert read_upload(F("Alex: Hi\r\nPriya: Hello".encode())) == "Alex: Hi\nPriya: Hello"


def test_read_upload_raises_on_invalid_utf8():
    try:
        read_upload(F(b"\xff\xfe"))
    except ValueError as e:
        assert "UTF-8" in str(e)
    else:
        raise AssertionError("bad bytes must raise ValueError")


def test_upload_file_option_and_success_message():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    [r for r in at.radio if r.label == "Transcript source"][0].set_value("Upload a file").run()
    assert not (errors := [e.message for e in at.exception]), errors
    up = at.get("file_uploader")
    assert len(up) == 1 and up[0].proto.label == "Upload a UTF-8 text file"
    up[0].set_value(("meeting.txt", "Alex: Hi\r\nPriya: Hello".encode(), "text/plain")).run(timeout=60)
    assert at.session_state["transcript"] == "Alex: Hi\nPriya: Hello", "the uploaded text becomes the transcript"
    assert any(s.value.startswith("Transcript ready: ") for s in at.success), "show st.success(describe_transcript(text)) after an upload"
    assert list(up[0].proto.type) == [".txt", ".vtt", ".srt"], "offer .txt files and the subtitle files .vtt and .srt, in this order"
    at.file_uploader[0].set_value(("broken.txt", b"\xff\xfe", "text/plain")).run(timeout=60)
    assert at.error and "UTF-8" in at.error[0].value, "a file that is not UTF-8 must show the message"
