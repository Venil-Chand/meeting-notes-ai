def format_action_item(item: dict) -> str:
    return f"{item['task']} — Owner: {item['owner']}; Deadline: {item['deadline']}"


def count_label(n: int, singular: str, plural: str) -> str:
    return f'{n} {singular if n == 1 else plural}'


SECTION_HELP = {
    "Summary": "A brief overview of the meeting.",
    "Decisions": "Only choices that were confirmed in the meeting.",
    "Action items": "Tasks with Unassigned and Not specified details.",
    "Open questions": "Questions that were still unresolved at the end.",
}


def results_sections(notes) -> list[tuple[str, list[str]]]:
    """Build four sections from meeting notes.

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

    # Summary: show text if not blank, else None recorded
    if summary:
        lines_summary = [summary]
    else:
        lines_summary = ["None recorded."]

    # Decisions: use 'text' values or empty list -> None recorded
    decision_lines = []
    for d in decisions:
        text = d.get("text", "")
        if text:
            decision_lines.append(text)
    if not decision_lines:
        decision_lines = ["None recorded."]

    # Action items: format each item
    action_lines = []
    for a in action_items:
        formatted = format_action_item(a)
        action_lines.append(formatted)
    if not action_lines:
        action_lines = ["None recorded."]

    # Open questions: use 'text' values or empty list -> None recorded
    question_lines = []
    for q in open_questions:
        text = q.get("text", "")
        if text:
            question_lines.append(text)
    if not question_lines:
        question_lines = ["None recorded."]

    return [
        ("Summary", lines_summary),
        ("Decisions", decision_lines),
        ("Action items", action_lines),
        ("Open questions", question_lines),
    ]


def format_duration(seconds: float) -> str:
    if seconds < 60:
        return f'{seconds:.1f} s'
    m, s = divmod(int(round(seconds)), 60)
    return f'{m} min {s} s'


def progress_text(done: int, total: int) -> str:
    return f"Processing part {done} of {total}"


def progress_message(model: str, done=None, total=None) -> str:
    if done is None:
        return f'Generating notes with {model}. This can take a minute on a laptop.'
    return f'Generating notes with {model}: part {done} of {total}.'
