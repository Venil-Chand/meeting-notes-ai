from meeting_notes.summary_checks import summary_warnings


def test_summary_warnings_with_all_issues():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: "I\'ll check the pricing page by Friday."'
    w = summary_warnings("The team decided to redesign the website by the 3rd with Jordan.", t)
    
    assert any("3" in x and "number" in x.lower() for x in w), f"Expected a warning about number 3, got: {w}"
    assert any("Jordan" in x for x in w), f"Expected a warning about Jordan, got: {w}"
    assert any("certain" in x.lower() for x in w), f"Expected a warning about certainty, got: {w}"


def test_summary_warnings_with_no_issues():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: "I\'ll check the pricing page by Friday."'
    assert summary_warnings("Priya will check the pricing page by Friday.", t) == []


def test_summary_warnings_empty_inputs():
    assert summary_warnings("", "") == []
