import copy

SAMPLE_TRANSCRIPT = "Pricing check-in"

EXAMPLE_RESULTS = {
    "Change of plans": {
        "summary": "Reconciled a change in migration schedule and reassignment of tasks.",
        "decisions": [],
        "action_items": [
            {
                "task": "Database migration",
                "owner": "Unassigned",
                "deadline": "Not specified",
                "quote": "I'll leave that unassigned."
            },
            {
                "task": "API endpoints",
                "owner": "Marcus",
                "deadline": "Not specified",
                "quote": "I'll handle the API endpoints instead."
            }
        ],
        "open_questions": []
    },
    "Office move": {
        "summary": "Agreed to relocate the office to Harbour Street in March.",
        "decisions": [
            {
                "text": "Relocate to Harbour Street",
                "quote": "We agreed to move to the Harbour Street office in March."
            }
        ],
        "action_items": [],
        "open_questions": []
    },
    "Pricing check-in": {
        "summary": "Review of pricing page status and discussion on potential redesign.",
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
                "text": "Redesign discussion",
                "quote": "Let's decide about the redesign after that."
            }
        ]
    },
    "Launch planning": {
        "summary": "Finalizing launch date and coordinating marketing assets with design team.",
        "decisions": [],
        "action_items": [
            {
                "task": "Coordinate with design team",
                "owner": "Taylor",
                "deadline": "Not specified",
                "quote": "I'll coordinate with the design team."
            }
        ],
        "open_questions": []
    },
    "Support rota": {
        "summary": "Assigning night shift coverage and planning swaps for next week.",
        "decisions": [],
        "action_items": [
            {
                "task": "Cover Thursday night shift",
                "owner": "Morgan",
                "deadline": "Thursday",
                "quote": "I can take Thursday and Friday."
            },
            {
                "task": "Cover Friday night shift",
                "owner": "Morgan",
                "deadline": "Friday",
                "quote": "I can take Thursday and Friday."
            }
        ],
        "open_questions": [
            {
                "text": "Night shift coverage",
                "quote": "Who is covering the night shift?"
            },
            {
                "text": "Swapping shifts next week",
                "quote": "Let's swap next week if needed."
            }
        ]
    }
}


def example_result(name: str):
    if name not in EXAMPLE_RESULTS:
        raise KeyError(f"Unknown sample {name!r}. Available: {', '.join(EXAMPLE_RESULTS)}")
    return copy.deepcopy(EXAMPLE_RESULTS[name])


def example_problems(results=None):
    from meeting_notes import samples
    
    if results is None:
        results = EXAMPLE_RESULTS
    
    problems = []
    
    for name, data in results.items():
        if name not in samples.SAMPLES:
            continue
            
        transcript = samples.SAMPLES[name]
        
        for item in data.get("decisions", []):
            quote = item.get("quote", "")
            if quote and quote not in transcript:
                problems.append(f"{name}: quote not found: {quote}")
                
        for item in data.get("action_items", []):
            quote = item.get("quote", "")
            if quote and quote not in transcript:
                problems.append(f"{name}: quote not found: {quote}")
                
        for item in data.get("open_questions", []):
            quote = item.get("quote", "")
            if quote and quote not in transcript:
                problems.append(f"{name}: quote not found: {quote}")
                
    return problems
