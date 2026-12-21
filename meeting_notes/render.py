def format_action_item(item: dict) -> str:
    return f"{item['task']} — Owner: {item['owner']}; Deadline: {item['deadline']}"


def results_sections(notes) -> list[tuple[str, list[str]]]:
    """Build four display sections from meeting notes.

    Accepts a MeetingNotes object (or anything with model_dump) as well as a dict.
    Returns a list of (title, lines) tuples in fixed order:
      Summary, Decisions, Action items, Open questions.
    Empty sections become ['None recorded.'].
    """
    if hasattr(notes, 'model_dump'):
        notes = notes.model_dump()

    summary = notes.get("summary", "")
    decisions = notes.get("decisions", [])
    action_items = notes.get("action_items", [])
    open_questions = notes.get("open_questions", [])

    lines_summary = [summary.strip()] if summary.strip() else []
    lines_decisions = [d["text"] for d in decisions] if decisions else []
    lines_action = [format_action_item(a) for a in action_items] if action_items else []
    lines_open = [q["text"] for q in open_questions] if open_questions else []

    return [
        ("Summary", lines_summary or ["None recorded."]),
        ("Decisions", lines_decisions or ["None recorded."]),
        ("Action items", lines_action or ["None recorded."]),
        ("Open questions", lines_open or ["None recorded."]),
    ]
