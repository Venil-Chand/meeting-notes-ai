import os

from streamlit.testing.v1 import AppTest

import meeting_notes.pipeline as pipeline


def test_long_transcript_chunked_flow(monkeypatch):
    """Test that long transcripts are handled via chunking and merged correctly."""
    # 1. Build a transcript longer than CHUNK_CHARS
    line = 'Alex: We talked about the launch plan again.\n'
    transcript = line * (pipeline.CHUNK_CHARS // len(line) + 5) + "Priya: I'll check the pricing page by Friday."
    assert len(transcript) > pipeline.CHUNK_CHARS

    # 2. Set up fake model and run app
    monkeypatch.setenv('MEETING_NOTES_FAKE_MODEL', '1')
    at = AppTest.from_file(os.path.abspath('app.py'))
    at.session_state['transcript'] = transcript
    at.run(timeout=60)

    # 3. Click Generate notes button
    generate_btn = [b for b in at.button if b.label == 'Generate notes'][0]
    generate_btn.click().run(timeout=60)

    # 4. Verify result: only one action item from Priya, deadline "Friday"
    assert [(a.owner, a.deadline) for a in at.session_state['notes'].action_items] == [('Priya', 'Friday')]
    assert not at.exception
