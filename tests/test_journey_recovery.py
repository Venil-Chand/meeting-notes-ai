import os

from streamlit.testing.v1 import AppTest


def test_journey(monkeypatch):
    monkeypatch.setenv('MEETING_NOTES_FAKE_MODEL', 'broken')
    at = AppTest.from_file(os.path.abspath('app.py'))
    at.session_state['transcript'] = "Priya: I'll check the pricing page by Friday."
    at.run(timeout=60)

    [b for b in at.button if b.label == 'Generate notes'][0].click()
    at.run(timeout=60)

    assert at.error
    assert 'notes' not in at.session_state

    monkeypatch.setenv('MEETING_NOTES_FAKE_MODEL', '1')
    [b for b in at.button if b.label == 'Try again'][0].click()
    at.run(timeout=60)

    assert at.session_state['notes'].action_items
    assert not at.error
