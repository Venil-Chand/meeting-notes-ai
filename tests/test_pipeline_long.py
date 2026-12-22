from meeting_notes.pipeline import generate_notes, CHUNK_CHARS
from meeting_notes.fake_client import FakeOllamaClient


def test_chunk_chars_constant():
    assert CHUNK_CHARS == 12000


def test_long_transcript_chunks():
    t = "Alex: We talked about the quarterly roadmap and the hiring plan in detail today.\n" * 400 + "Priya: I'll check the pricing page by Friday.\n"
    client, seen = FakeOllamaClient(), []
    n = generate_notes(t, client, "fake-model", on_progress=lambda done, total: seen.append((done, total)))
    assert len(client.calls) >= 5 and seen[-1][0] == seen[-1][1] == len(client.calls)
    assert [(a.owner, a.deadline) for a in n.action_items] == [("Priya", "Friday")]


def test_short_transcript_single_call():
    short = FakeOllamaClient()
    generate_notes("Priya: I'll check the pricing page by Friday.", short, "fake-model")
    assert len(short.calls) == 1
