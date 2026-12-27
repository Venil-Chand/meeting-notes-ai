import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes

os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"

def test_generate_notes_flow():
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    [r for r in at.radio if r.label == "Transcript source"][0].set_value("Try a sample").run()
    [b for b in at.button if b.label == "Use this sample"][0].click().run()
    [b for b in at.button if b.label == "Generate notes"][0].click().run()
    assert not (errors := [e.message for e in at.exception]), errors
    assert not at.error, f"the app shows an error after 'Generate notes': {[e.value for e in at.error]}"
    assert isinstance(at.session_state["notes"], MeetingNotes)
    text = " ".join(m.value for m in at.markdown)
    assert "Priya" in text and "Friday" in text

def test_model_and_timeout_reach_client():
    import meeting_notes.clients as clients
    from meeting_notes.fake_client import FakeOllamaClient
    
    asked = []
    
    class Client(FakeOllamaClient):
        def list_models(self):
            return ["gemma4:e4b", "other:1b"]
        
        def chat_json(self, model, *args, **kwargs):
            asked.append((model, self.chosen_timeout))
            return super().chat_json(model, *args, **kwargs)
    
    def make_client(timeout=120):
        client = Client()
        client.chosen_timeout = timeout
        return client
    
    original, clients.make_client = clients.make_client, make_client
    try:
        at = AppTest.from_file(os.path.abspath("app.py"))
        at.session_state["transcript"] = "Priya: I'll check the pricing page by Friday."
        at.run(timeout=60)
        [s for s in at.sidebar.selectbox if s.label == "Ollama model"][0].set_value("other:1b").run()
        [n for n in at.sidebar.number_input if n.label == "Timeout (seconds)"][0].set_value(45).run()
        [b for b in at.button if b.label == "Generate notes"][0].click().run(timeout=60)
        assert not (errors := [e.message for e in at.exception]), errors
        assert asked and set(asked) == {("other:1b", 45)}, f"model and timeout chosen: other:1b, 45; used: {asked}"
    finally:
        clients.make_client = original
