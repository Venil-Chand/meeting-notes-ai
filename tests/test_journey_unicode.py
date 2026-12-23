import os
import pytest

import streamlit.testing.v1 as st_testing
from meeting_notes.export_md import notes_to_markdown
from meeting_notes.export_csv import action_items_to_csv_bytes


def test_unicode_names_and_emoji_end_to_end(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv('MEETING_NOTES_FAKE_MODEL', '1')
    
    at = st_testing.AppTest.from_file(os.path.abspath('app.py'))
    at.session_state['transcript'] = "Priya: I'll check the pricing page by Friday. 🙂"
    at.run(timeout=60)
    
    [b for b in at.button if b.label == 'Generate notes'][0].click().run(timeout=60)
    
    [t for t in at.text_input if t.label == 'Owner 1'][0].input('María').run(timeout=60)
    [t for t in at.text_area if t.label == 'Summary'][0].input('José 🙂').run(timeout=60)
    
    notes = at.session_state['notes']
    
    assert notes.action_items[0].owner == 'María'
    assert 'María' in notes_to_markdown(notes)
    assert 'José 🙂' in notes_to_markdown(notes)
    csv_bytes = action_items_to_csv_bytes(notes.action_items)
    assert 'María' in csv_bytes.decode('utf-8-sig')
