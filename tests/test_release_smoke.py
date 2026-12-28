import os
import pytest
from meeting_notes.samples import SAMPLES, sample_names
from meeting_notes.export_md import notes_to_markdown
from meeting_notes.export_csv import action_items_to_csv
from streamlit.testing.v1 import AppTest


def find(widgets, label):
    return [w for w in widgets if w.label == label][0]


@pytest.mark.parametrize('name', sample_names())
def test_sample(name, monkeypatch):
    monkeypatch.setenv('MEETING_NOTES_FAKE_MODEL', '1')
    at = AppTest.from_file(os.path.abspath('app.py'))
    at.session_state['transcript'] = SAMPLES[name]
    at.run(timeout=60)
    find(at.button, 'Generate notes').click()
    at.run(timeout=60)
    find(at.text_area, 'Summary').input('Checked for the release')
    at.run(timeout=60)
    notes = at.session_state['notes']
    assert 'Checked for the release' in notes_to_markdown(notes)
    assert action_items_to_csv(notes.action_items).startswith('Task')
    assert not at.exception
