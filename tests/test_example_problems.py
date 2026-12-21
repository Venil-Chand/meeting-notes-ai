import copy
from meeting_notes import examples


def test_example_problems_empty():
    assert examples.example_problems() == []


def test_example_problems_with_missing_quote():
    data = copy.deepcopy(examples.EXAMPLE_RESULTS)
    data["Pricing check-in"]["action_items"].append({
        "task": "Invented",
        "owner": "Alex",
        "deadline": "Monday",
        "quote": "This sentence is not in the transcript."
    })
    problems = examples.example_problems(data)
    assert len(problems) == 1
    assert isinstance(problems[0], str)
    assert "Pricing check-in" in problems[0]


def test_example_problems_with_valid_quotes():
    data = copy.deepcopy(examples.EXAMPLE_RESULTS)
    # Ensure all quotes are present by not adding any new ones
    problems = examples.example_problems(data)
    assert problems == []


def test_example_problems_preserves_original():
    original = examples.EXAMPLE_RESULTS
    data = copy.deepcopy(original)
    data["Pricing check-in"]["action_items"].append({
        "task": "Invented",
        "owner": "Alex",
        "deadline": "Monday",
        "quote": "This sentence is not in the transcript."
    })
    
    problems = examples.example_problems(data)
    assert len(problems) == 1
    
    # Verify original is unchanged
    assert examples.example_problems() == []
