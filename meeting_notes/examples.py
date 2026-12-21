import copy

EXAMPLE_RESULTS = {
    "Pricing check-in": {
        "summary": "Review of the pricing page and proposed redesign.",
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
                "text": "Should we proceed with the redesign?",
                "quote": "The redesign is still open for discussion."
            }
        ]
    }
}


def example_result(name: str):
    return copy.deepcopy(EXAMPLE_RESULTS.get(name))
