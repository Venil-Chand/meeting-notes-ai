import copy
from meeting_notes.models import MeetingNotes

SAMPLE_DATA = {
    "Pricing check-in": {
        "summary": "Discussion about pricing page review and website redesign.",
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
    },
    "Launch planning": {
        "summary": "Finalizing launch date and scheduling press release.",
        "decisions": [
            {
                "text": "Marketing assets ready for Tuesday",
                "quote": "The marketing assets are ready for Tuesday."
            }
        ],
        "action_items": [],
        "open_questions": []
    },
    "Support rota": {
        "summary": "Assigning night shift coverage for the week.",
        "decisions": [],
        "action_items": [
            {
                "task": "Cover Monday and Wednesday",
                "owner": "Riley",
                "deadline": "This week",
                "quote": "I can take Monday and Wednesday."
            },
            {
                "task": "Cover Thursday through Saturday",
                "owner": "Quinn",
                "deadline": "This week",
                "quote": "I'll handle Thursday through Saturday."
            }
        ],
        "open_questions": [
            {
                "text": "Who is covering the night shift this week?",
                "quote": "Who is covering the night shift this week?"
            }
        ]
    },
    "Office move": {
        "summary": "Agreement to relocate the team to a new office.",
        "decisions": [
            {
                "text": "Move to Harbour Street office in March",
                "quote": "We agreed to move to the Harbour Street office in March."
            }
        ],
        "action_items": [],
        "open_questions": []
    },
    "Change of plans": {
        "summary": "Eva will prepare the quarterly report by next Tuesday, Finn will review Q3 budget figures only.",
        "decisions": [],
        "action_items": [
            {
                "task": "Prepare the quarterly report",
                "owner": "Eva",
                "deadline": "next Tuesday",
                "quote": "I'll prepare the quarterly report by next Tuesday."
            },
            {
                "task": "Review Q3 budget figures",
                "owner": "Finn",
                "deadline": "before then",
                "quote": "And I'll review just the Q3 budget figures before then."
            }
        ],
        "open_questions": []
    }
}

EXAMPLE_RESULTS = SAMPLE_DATA


def example_result(name: str):
    if name not in EXAMPLE_RESULTS:
        raise KeyError(f"Unknown example {name!r}. Available: {', '.join(EXAMPLE_RESULTS)}")
    return copy.deepcopy(EXAMPLE_RESULTS[name])


def example_problems(results=None):
    import sys
    sys.path.insert(0, '.')
    from meeting_notes.samples import SAMPLES
    
    if results is None:
        results = EXAMPLE_RESULTS
    
    problems = []
    
    for name, data in results.items():
        sample_text = SAMPLES.get(name, "")
        
        for item in data.get("decisions", []):
            quote = item.get("quote", "")
            if quote and quote not in sample_text:
                problems.append(f"{name}: quote not found: {quote}")
        
        for item in data.get("action_items", []):
            quote = item.get("quote", "")
            if quote and quote not in sample_text:
                problems.append(f"{name}: quote not found: {quote}")
        
        for item in data.get("open_questions", []):
            quote = item.get("quote", "")
            if quote and quote not in sample_text:
                problems.append(f"{name}: quote not found: {quote}")
    
    return problems


def example_notes(name: str) -> MeetingNotes:
    return MeetingNotes.model_validate(example_result(name))
