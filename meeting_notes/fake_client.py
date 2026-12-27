import json

FAKE_NOTES_JSON = json.dumps({
    "summary": "Pricing check-in discussion",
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
            "text": "Should the website be redesigned?",
            "quote": "Maybe we should redesign the website."
        }
    ]
})


class FakeOllamaClient:
    def __init__(self, responses=None, broken=False):
        self.responses = list(responses) if responses is not None else [FAKE_NOTES_JSON]
        self.broken = broken
        self.calls = []

    def list_models(self):
        return ["fake-model"]

    def chat_json(self, model, system, user, schema=None):
        self.calls.append((model, system, user))
        if self.broken:
            return "this is not json"
        if self.responses:
            return self.responses.pop(0)
        return FAKE_NOTES_JSON
