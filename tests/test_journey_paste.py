import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from streamlit.testing.v1 import AppTest
from meeting_notes.samples import SAMPLES
from meeting_notes.export_md import notes_to_markdown


def find(widgets, label):
    return [w for w in widgets if w.label == label][0]


def test_journey(monkeypatch):
    monkeypatch.setenv('MEETING_NOTES_FAKE_MODEL', '1')
    at = AppTest.from_file(os.path.abspath('app.py')).run(timeout=60)

    find(at.radio, 'Transcript source').set_value('Paste').run(timeout=60)

    find(at.text_area, 'Meeting transcript').input(SAMPLES['Pricing check-in'])
    find(at.button, 'Use this transcript').click().run(timeout=60)

    find(at.button, 'Generate notes').click().run(timeout=60)

    find(at.text_area, 'Summary').input('Edited summary').run(timeout=60)

    text = notes_to_markdown(at.session_state['notes'])
    assert 'Edited summary' in text
    assert 'Priya' in text
    assert 'Friday' in text
    assert not at.exception
