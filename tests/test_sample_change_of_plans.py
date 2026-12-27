from meeting_notes.samples import SAMPLES
from meeting_notes.examples import example_result


def test_change_of_plans_transcript_contains_keywords():
    t = SAMPLES["Change of plans"]
    low = t.lower()
    assert "i meant" in low and "instead" in low and ("never mind" in low or "no need to" in low)


def test_change_of_plans_example_result_structure():
    r = example_result("Change of plans")
    
    # Check action items exist and have correct keys
    assert r["action_items"]
    for a in r["action_items"]:
        assert set(a.keys()) == {"task", "owner", "deadline", "quote"}
        assert a["quote"] in SAMPLES["Change of plans"]
    
    # Check decisions and open questions have correct keys
    for x in r["decisions"] + r["open_questions"]:
        assert set(x.keys()) == {"text", "quote"}


def test_change_of_plans_example_result_values():
    r = example_result("Change of plans")
    
    # Check no None values for owner or deadline
    for a in r["action_items"]:
        assert a["owner"] is not None
        assert a["deadline"] is not None
        
        if a["owner"] == "Unassigned":
            assert a["owner"] == "Unassigned"
        else:
            assert isinstance(a["owner"], str)
            
        if a["deadline"] == "Not specified":
            assert a["deadline"] == "Not specified"
        else:
            assert isinstance(a["deadline"], str)
