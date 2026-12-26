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
    assert [t for t, _ in s] == ["Summary", "Decisions", "Action items", "Open questions"]
    assert s[0][1] == ["Priya will review pricing."]
    assert s[1][1] == ["None recorded."]
    assert s[2][1] == ["Check the pricing page — Owner: Priya; Deadline: Friday"]
    assert s[3][1] == ["Should the website be redesigned?"]


def test_results_sections_empty():
    notes = {
        "summary": "",
        "decisions": [],
        "action_items": [],
        "open_questions": [],
    }
    result = results_sections(notes)
    assert result[0][1] == ["None recorded."]


def test_results_sections_with_decisions():
    notes = {
        "summary": "",
        "decisions": [{"text": "Launch on Tuesday", "quote": "q"}],
        "action_items": [],
        "open_questions": [],
    }
    result = results_sections(notes)
    assert result[1][1] == ["Launch on Tuesday"]


def test_results_sections_empty_summary():
    notes = {
        "summary": "",
        "decisions": [],
        "action_items": [],
        "open_questions": [],
    }
    s = results_sections(notes)
    assert s[0][1] == ["None recorded."]
