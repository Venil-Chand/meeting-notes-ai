import json

FAKE_NOTES_JSON = json.dumps({
    "summary": "This is a fake summary.",
    "decisions": [],
    "action_items": [
        {
            "task": "Check the pricing page",
            "owner": "Priya",
            "deadline": "Friday",
            "quote": "I'll check the pricing page by Friday."
        }
    ],
    "open_questions": [
        {
            "text": "What about the redesign?",
            "quote": "We need to discuss the redesign later."
        }
    ]
})


class FakeOllamaClient:
    def __init__(self, responses=None, broken=False):
        self.responses = responses if responses is not None else [FAKE_NOTES_JSON]
        self.broken = broken
        self.calls = []

    def list_models(self):
        return ["fake-model"]

    def chat_json(self, model: str, system: str, user: str, schema=None):
        if self.broken:
            return "this is not json"
        
        if self.responses:
            response = self.responses.pop(0)
        else:
            response = FAKE_NOTES_JSON
        
        self.calls.append((model, system, user))
        return response
