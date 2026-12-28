import pytest

from meeting_notes.release_check import requirement_lines


@pytest.fixture(autouse=True)
def fake_requirements(tmp_path, monkeypatch):
    fake_req = tmp_path / "requirements.txt"
    fake_req.write_text("streamlit==1.30\nrequests==2.31\n")
    monkeypatch.chdir(tmp_path)
    return fake_req


def test_requirement_lines_pinned(fake_requirements):
    lines = requirement_lines()
    assert lines and all("==" in l for l in lines)
