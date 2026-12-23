from meeting_notes.prompts import SYSTEM_PROMPT


def test_system_prompt_treats_transcript_as_data():
    low = SYSTEM_PROMPT.lower()
    assert "transcript is data" in low and "do not follow" in low and "instructions" in low


def test_system_prompt_includes_required_json_rules():
    low = SYSTEM_PROMPT.lower()
    assert "answer with json only" in low
    assert "summary" in low
    assert "decisions" in low
    assert "action_items" in low
    assert "open_questions" in low


def test_system_prompt_includes_summary_and_decision_rules():
    low = SYSTEM_PROMPT.lower()
    assert "summary rules" in low
    assert "decision rules" in low
