from meeting_notes.pipeline import generate_notes
from meeting_notes.fake_client import FakeOllamaClient


def test_t0206_09():
    c = FakeOllamaClient()
    generate_notes("Alex: We talk.\n" * 1200 + "Priya: I'll check the pricing page by Friday.", c, "fake-model")
    assert len(c.calls) > 1 and all("Participants: Alex, Priya" in user for _, _, user in c.calls)
