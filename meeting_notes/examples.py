import copy

EXAMPLE_RESULTS = {
    "Pricing check-in": {
        "summary": "Discussion about pricing strategy and page updates.",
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
                "text": "Should we consider a redesign of the pricing table?",
                "quote": "The current layout feels outdated."
            }
        ]
    }
}


def example_result(name: str):
    return copy.deepcopy(EXAMPLE_RESULTS[name])
