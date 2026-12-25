import copy

SAMPLE_DATA = {
    "Pricing check-in": {
        "summary": "Discussion on pricing page review and website redesign.",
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
                "text": "Redesign the website",
                "quote": "Let's decide about the redesign after that."
            }
        ]
    }
}

EXAMPLE_RESULTS = SAMPLE_DATA.copy()


def example_result(name: str):
    return copy.deepcopy(EXAMPLE_RESULTS[name])
