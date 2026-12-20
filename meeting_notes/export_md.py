def notes_to_markdown(summary, decisions, action_items, questions):
    md = f"# Meeting Notes\n\n## Summary\n{summary if summary else '_None_'}\n\n## Decisions\n{', '.join(decisions) if decisions else '_None_'}\n\n## Action items\n"
    for item in action_items:
        md += f"- **Task:** {item['task']}\n  **Owner:** {item['owner']}\n  **Deadline:** {item['deadline']}\n  **Quote:** {item['quote']}\n\n"
    md += "\n## Open questions\n"
    for question in questions:
        md += f"- {question}\n"
    return md
