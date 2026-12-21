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
    },
    "Office move": {
        "summary": "Agreement to relocate the team to Harbour Street.",
        "decisions": [
            {
                "text": "Move to the Harbour Street office in March",
                "quote": "We agreed to move to the Harbour Street office in March."
            }
        ],
        "action_items": [
            {
                "task": "Update calendar invite",
                "owner": "Taylor",
                "deadline": "Before the move",
                "quote": "I'll update the calendar invite."
            }
        ],
        "open_questions": []
    }
}


def example_result(name: str):
    return copy.deepcopy(EXAMPLE_RESULTS[name])
