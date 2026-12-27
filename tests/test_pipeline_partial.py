import re
from meeting_notes.pipeline import generate_notes, GenerationError
from meeting_notes.fake_client import FakeOllamaClient, FAKE_NOTES_JSON


def test_partial_failure_collects_warnings():
    """If one chunk fails, the notes from successful chunks are returned with a warning."""
    t = "Alex: We talked about the roadmap in detail today.\n" * 400 + "Priya: I'll check the pricing page by Friday.\n"
    # First two responses fail (ValueError), then three succeed.
    client = FakeOllamaClient(responses=['bad'] * 2 + [FAKE_NOTES_JSON] * 3)
    notes = generate_notes(t, client, "fake-model")
    
    assert notes.action_items, "the parts that could be read must still give their action items"
    told = r"Part \d+ of \d+ could not be processed\. Decisions and tasks from this part are missing\."
    assert any(re.fullmatch(told, w) for w in notes.warnings), f"the warning about the failed part must be in the notes that generate_notes returns, but n.warnings is {notes.warnings}"


def test_total_failure_raises_generation_error():
    """If all chunks fail, a GenerationError is raised."""
    t = "Alex: We talked about the roadmap in detail today.\n" * 400 + "Priya: I'll check the pricing page by Friday.\n"
    try:
        generate_notes(t, FakeOllamaClient(responses=["bad"] * 200), "fake-model")
    except GenerationError:
        pass
    else:
        raise AssertionError("expected GenerationError")


def test_single_chunk_success():
    """A single chunk that succeeds should work normally."""
    t = "Alex: We talked about the roadmap in detail today.\n" * 400 + "Priya: I'll check the pricing page by Friday.\n"
    client = FakeOllamaClient(responses=[FAKE_NOTES_JSON])
    notes = generate_notes(t, client, "fake-model")
    assert notes.action_items
