import os
from pathlib import Path

import pytest

from streamlit.testing.v1 import AppTest

from meeting_notes.ui_input import read_upload
from meeting_notes.export_csv import action_items_to_csv


class Upload:
    """Tiny class that stands in for an uploaded file."""
    def getvalue(self) -> bytes:
        return b"Alex: Hi.\r\nPriya: I'll check the pricing page by Friday.\r\n"


def test_upload_journey_crlf():
    text = read_upload(Upload())
    assert '\r' not in text

    monkeypatch = pytest.MonkeyPatch()
    monkeypatch.setenv('MEETING_NOTES_FAKE_MODEL', '1')

    at = AppTest.from_file(Path(os.path.abspath('app.py')))
    at.session_state['transcript'] = text
    at.run(timeout=60)

    [b for b in at.button if b.label == 'Generate notes'][0].click()
    at.run(timeout=60)

    table = action_items_to_csv(at.session_state['notes'].action_items)
    assert 'Priya' in table
    assert 'Friday' in table

    exception_block = at.exception
    if exception_block:
        raise exception_block.exception
