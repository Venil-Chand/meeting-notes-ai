import os
from meeting_notes.ui_input import read_upload
from meeting_notes.export_csv import action_items_to_csv
import streamlit.testing.v1 as st_testing


class Upload:
    def getvalue(self):
        return "Alex: Hi.\r\nPriya: I'll check the pricing page by Friday.\r\n".encode('utf-8')


def test_upload_crlf_journey(monkeypatch):
    monkeypatch.setenv('MEETING_NOTES_FAKE_MODEL', '1')
    
    text = read_upload(Upload())
    assert '\r' not in text
    
    at = st_testing.AppTest.from_file(os.path.abspath('app.py'))
    at.session_state['transcript'] = text
    at.run(timeout=60)
    
    [b for b in at.button if b.label == 'Generate notes'][0].click()
    at.run(timeout=60)
    
    table = action_items_to_csv(at.session_state['notes'].action_items)
    assert 'Priya' in table
    assert 'Friday' in table
    assert not at.exception
