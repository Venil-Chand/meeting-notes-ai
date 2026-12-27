import json
from meeting_notes.fake_client import FakeOllamaClient
from meeting_notes.ollama_client import OllamaError
from meeting_notes.pipeline import generate_notes


def test_long_transcript_generates_one_final_summary():
    t = "Alex: We talked about the roadmap in detail today.\n" * 400 + "Priya: I'll check the pricing page by Friday."
    answer = lambda summary, decisions=(): json.dumps({"summary": summary, "decisions": list(decisions), "action_items": [], "open_questions": []})
    seen = []
    generate_notes(t, FakeOllamaClient(), "fake-model", on_progress=lambda done, total: seen.append(total))
    said = [f"Part {i} was about topic {i}." for i in range(1, seen[-1] + 1)]
    client = FakeOllamaClient(responses=[*map(answer, said), answer("The whole meeting in one sentence.", [{"text": "Buy a boat", "quote": "We agreed to buy a boat."}])])
    notes = generate_notes(t, client, "fake-model")
    assert len(client.calls) == len(said) + 1, (len(client.calls), "calls for", len(said), "parts")
    assert all(s in client.calls[-1][2] for s in said), ("the last question holds the summaries of all parts", client.calls[-1][2][-400:])
    assert notes.summary == "The whole meeting in one sentence.", notes.summary
    assert not notes.decisions, ("only the summary of the last answer is used", notes.decisions)


def test_long_transcript_fails_last_question_uses_joined_summaries():
    t = "Alex: We talked about the roadmap in detail today.\n" * 400 + "Priya: I'll check the pricing page by Friday."
    answer = lambda summary, decisions=(): json.dumps({"summary": summary, "decisions": list(decisions), "action_items": [], "open_questions": []})
    said = [f"Part {i} was about topic {i}." for i in range(1, 5)]
    
    class Stops(FakeOllamaClient):
        def chat_json(self, *args, **kwargs):
            if len(self.calls) >= len(said):
                raise OllamaError("stopped")
            return super().chat_json(*args, **kwargs)
    
    for client in (Stops(responses=[*map(answer, said)]), FakeOllamaClient(responses=[*map(answer, said), "bad", "bad"]), FakeOllamaClient(responses=[*map(answer, said), answer("")])):
        notes = generate_notes(t, client, "fake-model")
        assert all(s in notes.summary for s in said), ("the summaries of the parts stay when the last question fails", notes.summary)


def test_short_transcript_needs_one_call():
    short = FakeOllamaClient()
    generate_notes("Priya: I'll check the pricing page by Friday.", short, "fake-model")
    assert len(short.calls) == 1, "a short transcript needs one call"
