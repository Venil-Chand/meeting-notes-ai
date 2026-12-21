from copy import deepcopy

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
                "text": "Should we consider a redesign of the pricing section?",
                "quote": ""
            }
        ]
    },
    "Office move": {
        "summary": "Agreement on relocating to Harbour Street.",
        "decisions": [
            {
                "text": "Move to the Harbour Street office in March",
                "quote": "We agreed to move to the Harbour Street office in March."
            }
        ],
        "action_items": [],
        "open_questions": []
    }
}


def example_result(name: str):
    return deepcopy(EXAMPLE_RESULTS.get(name))


def example_notes(name: str):
    raw = EXAMPLE_RESULTS.get(name)
    if raw is None:
        return None
    from meeting_notes.models import MeetingNotes
    return MeetingNotes.model_validate(raw)


SAMPLES = {
    "Pricing check-in": '''Alex: "Maybe we should redesign the website."
Priya: "I'll check the pricing page by Friday."
Alex: "Let's decide about the redesign after that."''',
    "Office move": '''Jordan: "We need to finalize the office location."
Sam: "The Harbour Street site looks perfect for our team."
Taylor: "We agreed to move to the Harbour Street office in March."'''
}


def example_problems(results=None):
    if results is None:
        results = EXAMPLE_RESULTS
    
    problems = []
    
    for name, data in results.items():
        if name not in SAMPLES:
            continue
            
        sample_text = SAMPLES[name]
        
        for item in data.get("decisions", []):
            quote = item.get("quote", "")
            if quote and quote not in sample_text:
                problems.append(f'{name}: quote not found: {quote}')
                
        for item in data.get("action_items", []):
            quote = item.get("quote", "")
            if quote and quote not in sample_text:
                problems.append(f'{name}: quote not found: {quote}')
                
        for item in data.get("open_questions", []):
            quote = item.get("quote", "")
            if quote and quote not in sample_text:
                problems.append(f'{name}: quote not found: {quote}')
                
    return problems
