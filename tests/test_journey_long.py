import os

from streamlit.testing.v1 import AppTest

import meeting_notes.pipeline as pipeline


def test_journey(monkeypatch):
    CHUNK_CHARS = pipeline.CHUNK_CHARS
    line = 'Alex: We talked about the launch plan again.\n'
    transcript = line * (CHUNK_CHARS // len(line) + 5) + "Priya: I'll check the pricing page by Friday."
    assert len(transcript) > CHUNK_CHARS

    monkeypatch.setenv('MEETING_NOTES_FAKE_MODEL', '1')
    at = AppTest.from_file(os.path.abspath('app.py'))
    at.session_state['transcript'] = transcript
    at.run(timeout=60)

    [b for b in at.button if b.label == 'Generate notes'][0].click()
    at.run(timeout=60)

    assert [(a.owner, a.deadline) for a in at.session_state['notes'].action_items] == [('Priya', 'Friday')]
    assert not at.exception
