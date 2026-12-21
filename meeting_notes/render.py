def format_action_item(item: dict) -> str:
    return f"{item['task']} — Owner: {item['owner']}; Deadline: {item['deadline']}"


def results_sections(notes: dict) -> list[tuple[str, list[str]]]:
    """Build the four display sections from meeting notes.

    Returns a list of (title, lines) tuples in fixed order:
        Summary, Decisions, Action items, Open questions.
    Empty sections become ['None recorded.'].
    """
    summary_text = notes.get("summary", "")
    decisions = notes.get("decisions", [])
    action_items = notes.get("action_items", [])
    open_questions = notes.get("open_questions", [])

    # Summary: show text if not blank, else None recorded.
    if summary_text:
        summary_lines = [summary_text]
    else:
        summary_lines = ["None recorded."]

    # Decisions: use their 'text' values or empty list -> None recorded.
    decision_texts = [d.get("text", "") for d in decisions]
    if decision_texts:
        decisions_lines = decision_texts
    else:
        decisions_lines = ["None recorded."]

    # Action items: format each item, or None recorded.
    action_lines = [format_action_item(item) for item in action_items]
    if action_lines:
        pass  # keep formatted lines
    else:
        action_lines = ["None recorded."]

    # Open questions: use their 'text' values or empty list -> None recorded.
    question_texts = [q.get("text", "") for q in open_questions]
    if question_texts:
        questions_lines = question_texts
    else:
        questions_lines = ["None recorded."]

    return [
        ("Summary", summary_lines),
        ("Decisions", decisions_lines),
        ("Action items", action_lines),
        ("Open questions", questions_lines),
    ]
