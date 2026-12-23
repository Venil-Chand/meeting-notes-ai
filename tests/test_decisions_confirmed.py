from meeting_notes.decisions import is_confirmed_decision


def test_is_confirmed_decision_positive_cases():
    for t in ("We agreed to launch on Tuesday.", "Decision: we keep the current price.", "Let's go with the blue logo.",
              "Approved: the new budget.", "Final call: we ship on Monday.", "We signed off on the plan."):
        assert is_confirmed_decision(t), f"Failed for: {t}"


def test_is_confirmed_decision_negative_cases():
    for t in ("We decided against the redesign.", "Maybe we should redesign the website.", "I'll check the pricing page by Friday."):
        assert not is_confirmed_decision(t), f"Failed for: {t}"


def test_is_confirmed_decision_mixed_case():
    assert is_confirmed_decision("WE AGREED TO LAUNCH ON TUESDAY.")
    assert not is_confirmed_decision("We decided against the redesign.")
