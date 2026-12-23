from meeting_notes.render import results_sections


def test_results_sections_with_data():
    notes = {
        "summary": "Priya will review pricing.",
        "decisions": [],
        "action_items": [
            {"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "q"}
        ],
        "open_questions": [{"text": "Should the website be redesigned?", "quote": "q"}],
    }
    s = results_sections(notes)
    titles = [t for t, _ in s]
    assert titles == ["Summary", "Decisions", "Action items", "Open questions"]
    assert s[0][1] == ["Priya will review pricing."]
    assert s[1][1] == ["None recorded."]
    assert s[2][1] == ["Check the pricing page — Owner: Priya; Deadline: Friday"]
    assert s[3][1] == ["Should the website be redesigned?"]


def test_results_sections_all_empty():
    notes = {
        "summary": "",
        "decisions": [],
        "action_items": [],
        "open_questions": [],
    }
    s = results_sections(notes)
    assert s[0][1] == ["None recorded."]
    assert s[1][1] == ["None recorded."]
    assert s[2][1] == ["None recorded."]
    assert s[3][1] == ["None recorded."]


def test_results_sections_partial_empty():
    notes = {
        "summary": "Some summary text.",
        "decisions": [{"text": "We decided to use blue."}],
        "action_items": [],
        "open_questions": [{"text": "Is the font okay?"}],
    }
    s = results_sections(notes)
    assert s[0][1] == ["Some summary text."]
    assert s[1][1] == ["We decided to use blue."]
    assert s[2][1] == ["None recorded."]
    assert s[3][1] == ["Is the font okay?"]
