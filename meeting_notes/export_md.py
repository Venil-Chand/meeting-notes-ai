def notes_to_markdown(summary: str, decisions: list, action_items: list, questions: list) -> str:
    """Convert meeting notes into a Markdown string with fixed headings.
    
    Args:
        summary: The summary text of the meeting.
        decisions: A list of decision dictionaries (currently unused in output but kept for signature).
        action_items: A list of dictionaries containing 'task', 'owner', 'deadline', and 'quote'.
        questions: A list of open question strings.
    
    Returns:
        A Markdown-formatted string with sections for Summary, Decisions, Action items, and Open questions.
        Empty sections are represented by '_None_'.
    """
    lines = []
    
    # Summary section
    lines.append("## Summary")
    if summary:
        lines.append(summary)
    else:
        lines.append("_None_")
    lines.append("")
    
    # Decisions section
    lines.append("## Decisions")
    if decisions:
        for decision in decisions:
            lines.append(f"- {decision.get('description', '')}")
    else:
        lines.append("_None_")
    lines.append("")
    
    # Action items section
    lines.append("## Action items")
    if action_items:
        for item in action_items:
            task = item.get('task', '')
            owner = item.get('owner', '')
            deadline = item.get('deadline', '')
            quote = item.get('quote', '')
            lines.append(f"- **{task}** (Owner: {owner}, Deadline: {deadline})")
            if quote:
                lines.append(f"  > {quote}")
    else:
        lines.append("_None_")
    lines.append("")
    
    # Open questions section
    lines.append("## Open questions")
    if questions:
        for question in questions:
            lines.append(f"- {question}")
    else:
        lines.append("_None_")
    
    return "\n".join(lines)
