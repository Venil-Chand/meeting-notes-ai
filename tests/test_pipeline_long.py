import json
from meeting_notes.pipeline import generate_notes, CHUNK_CHARS
from meeting_notes.fake_client import FakeOllamaClient


def test_chunk_chars_constant():
    assert CHUNK_CHARS == 12000


def test_long_transcript_progress_callback():
    filler = "Alex: We talked about the quarterly roadmap and the hiring plan in detail today.\n" * 400
    t = filler + "Priya: I'll check the pricing page by Friday.\n"
    client, seen = FakeOllamaClient(), []
    n = generate_notes(t, client, "fake-model", on_progress=lambda done, total: seen.append((done, total)))
    parts = seen[-1][1]
    assert parts >= 5 and seen == [(i, parts) for i in range(1, parts + 1)], ("on_progress is called after every part", seen)
    assert len(client.calls) >= parts, (len(client.calls), "calls for", parts, "parts")
    assert [(a.owner, a.deadline) for a in n.action_items] == [("Priya", "Friday")]


def test_short_transcript_no_progress():
    short = FakeOllamaClient()
    generate_notes("Priya: I'll check the pricing page by Friday.", short, "fake-model")
    assert len(short.calls) == 1


def test_long_transcript_cleaning_applies_to_merged_result():
    answer = json.dumps({"summary": "The pricing page.", "decisions": [], "open_questions": [{"text": "Who calls the customer?", "quote": "Nobody ever said this sentence."}],
                     "action_items": [{"task": "Check the pricing page", "owner": "me", "deadline": "friday", "quote": "I'll check the pricing page by Friday."}]})
    
    def facts(text):
        notes = generate_notes(text, FakeOllamaClient(responses=[answer] * 50), "fake-model")
        return [(a.task, a.owner, a.deadline) for a in notes.action_items], [q.text for q in notes.open_questions], notes.warnings
    
    filler = "Alex: We talked about the quarterly roadmap and the hiring plan in detail today.\n" * 400
    meeting = "Priya: I'll check the pricing page by Friday.\nAlex: Who calls the customer?"
    
    assert facts(filler + meeting) == facts(meeting), ("the notes of a long transcript go through the same cleaning lines as those of a short one", facts(filler + meeting), facts(meeting))
