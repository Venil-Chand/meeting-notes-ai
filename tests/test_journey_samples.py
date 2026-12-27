import os

import streamlit.testing.v1 as st_testing

from meeting_notes.samples import sample_names


def test_journey(monkeypatch):
    monkeypatch.setenv('MEETING_NOTES_FAKE_MODEL', '1')
    for name in sample_names():
        at = st_testing.AppTest.from_file(os.path.abspath('app.py')).run(timeout=60)

        [s for s in at.selectbox if s.label == 'Sample transcript'][0].set_value(name).run(timeout=60)
        [b for b in at.button if b.label == 'Use this sample'][0].click().run(timeout=60)
        [b for b in at.button if b.label == 'Generate notes'][0].click().run(timeout=60)

        assert not at.exception, name
        assert at.session_state['notes'].summary, name
