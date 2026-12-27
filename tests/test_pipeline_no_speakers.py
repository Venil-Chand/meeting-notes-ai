from meeting_notes.chunking import format_turns
from meeting_notes.pipeline import generate_notes
from meeting_notes.fake_client import FakeOllamaClient


def test_format_turns_with_empty_speaker():
    assert format_turns([("Alex", "Hi."), ("", "We agreed to launch.")]) == "Alex: Hi.\nWe agreed to launch."


def test_generate_notes_long_transcript_no_speakers():
    text = "We talked about the roadmap and the hiring plan in detail today.\n" * 300
    client = FakeOllamaClient()
    notes = generate_notes(text, client, "fake-model")
    assert len(client.calls) >= 3 and notes.summary
    assert ": We talked" not in str(client.calls), "a turn without a speaker has no colon in front"


def test_generate_notes_short_transcript_no_speakers():
    text = "We talked about the roadmap today. " * 500
    client = FakeOllamaClient()
    notes = generate_notes(text, client, "fake-model")
    assert len(client.calls) >= 3 and notes.summary
    assert ": We talked" not in str(client.calls), "a turn without a speaker has no colon in front"
