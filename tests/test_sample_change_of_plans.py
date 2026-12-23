from meeting_notes.samples import SAMPLES
from meeting_notes.examples import example_result


def test_change_of_plans_transcript_contains_correction_markers():
    t = SAMPLES["Change of plans"]
    low = t.lower()
    assert "i meant" in low
    assert "instead" in low
    assert ("never mind" in low or "no need to" in low)


def test_change_of_plans_example_result_has_action_items_with_quotes():
    r = example_result("Change of plans")
    assert r["action_items"]
    for a in r["action_items"]:
        if a["quote"]:
            assert a["quote"] in SAMPLES["Change of plans"]


def test_change_of_plans_example_result_structure():
    r = example_result("Change of plans")
    assert "summary" in r
    assert "decisions" in r
    assert "action_items" in r
    assert "open_questions" in r
