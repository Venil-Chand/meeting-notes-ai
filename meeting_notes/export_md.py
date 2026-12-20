def notes_to_markdown(summary, decisions, action_items, questions):
    lines = []
    
    lines.append("## Summary")
    if summary:
        lines.append(summary)
    else:
        lines.append("_None_")
    
    lines.append("")
    lines.append("## Decisions")
    if decisions:
        for d in decisions:
            lines.append(f"- {d}")
    else:
        lines.append("_None_")
    
    lines.append("")
    lines.append("## Action items")
    if action_items:
        for item in action_items:
            task = item.get("task", "")
            owner = item.get("owner", "")
            deadline = item.get("deadline", "")
            quote = item.get("quote", "")
            lines.append(f"- **{task}** (Owner: {owner}, Deadline: {deadline})")
            if quote:
                lines.append(f"  > {quote}")
    else:
        lines.append("_None_")
    
    lines.append("")
    lines.append("## Open questions")
    if questions:
        for q in questions:
            lines.append(f"- {q}")
    else:
        lines.append("_None_")
    
    return "\n".join(lines)
