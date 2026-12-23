import logging
from meeting_notes.pipeline import generate_notes
from meeting_notes.fake_client import FakeOllamaClient


def test_generate_notes_does_not_log_transcript():
    records = []
    
    class H(logging.Handler):
        def emit(self, r):
            records.append(r.getMessage())
    
    h = H(level=logging.DEBUG)
    root = logging.getLogger()
    root.addHandler(h)
    root.setLevel(logging.DEBUG)
    
    secret = "Zanzibar-quarterly-acquisition-codeword"
    transcript = f"Priya: I'll check the pricing page by Friday. {secret}"
    
    generate_notes(transcript, FakeOllamaClient(), "fake-model")
    
    root.removeHandler(h)
    
    assert any("characters" in m for m in records), records
    assert not any(secret in m or "pricing page" in m for m in records), records


def test_generate_notes_logs_timings():
    import time
    from unittest.mock import patch
    
    records = []
    
    class H(logging.Handler):
        def emit(self, r):
            records.append(r.getMessage())
    
    h = H(level=logging.DEBUG)
    root = logging.getLogger()
    root.addHandler(h)
    root.setLevel(logging.DEBUG)
    
    transcript = "Priya: I'll check the pricing page by Friday."
    
    with patch('time.time') as mock_time:
        mock_time.side_effect = [0.0, 1.5]
        
        generate_notes(transcript, FakeOllamaClient(), "fake-model")
    
    root.removeHandler(h)
    
    assert any("Generating notes" in m for m in records), records


def test_generate_notes_logs_with_different_models():
    records = []
    
    class H(logging.Handler):
        def emit(self, r):
            records.append(r.getMessage())
    
    h = H(level=logging.DEBUG)
    root = logging.getLogger()
    root.addHandler(h)
    root.setLevel(logging.DEBUG)
    
    transcript = "Priya: I'll check the pricing page by Friday."
    
    generate_notes(transcript, FakeOllamaClient(), "fake-model")
    generate_notes(transcript, FakeOllamaClient(), "another-model")
    
    root.removeHandler(h)
    
    assert len(records) == 2, records
    assert any("fake-model" in m for m in records), records
    assert any("another-model" in m for m in records), records
