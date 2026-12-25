import copy

SAMPLE = {
    "summary": "Pricing check-in discussion.",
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

EXAMPLE_RESULTS = {"Pricing check-in": SAMPLE}


def example_result(name):
    return copy.deepcopy(EXAMPLE_RESULTS.get(name, {}))
