

from meeting_notes.models import ActionItem, Decision, OpenQuestion, MeetingNotes


def lines_to_decisions(text: str, previous: list[Decision]) -> list[Decision]:
    """Convert a multi-line text into a list of Decision objects."""
    quotes = {d.text: d.quote for d in previous}
    return [
        Decision(text=l.strip(), quote=quotes.get(l.strip(), ''))
        for l in text.splitlines()
        if l.strip()
    ]


def lines_to_questions(text: str, previous: list[OpenQuestion]) -> list[OpenQuestion]:
    """Convert a multi-line text into a list of OpenQuestion objects."""
    quotes = {q.text: q.quote for q in previous}
    return [
        OpenQuestion(text=l.strip(), quote=quotes.get(l.strip(), ''))
        for l in text.splitlines()
        if l.strip()
    ]


def items_to_lines(items: list[Decision]) -> str:
    """Join a list of Decision objects into a single string with newlines."""
    return '\n'.join(d.text for d in items)


def items_to_lines_questions(items: list[OpenQuestion]) -> str:
    """Join a list of OpenQuestion objects into a single string with newlines."""
    return '\n'.join(q.text for q in items)


def update_action_item(notes: MeetingNotes, index: int, task: str, owner: str, deadline: str) -> MeetingNotes:
    """Update an action item at the given index.
    
    Args:
        notes: The original meeting notes.
        index: The 0-based index of the action item to update.
        task: The new task text (blank raises ValueError).
        owner: The new owner (blank becomes 'Unassigned').
        deadline: The new deadline (blank becomes 'Not specified').
    
    Returns:
        A new MeetingNotes instance with the updated action item.
    
    Raises:
        ValueError: If the task is blank.
    """
    if not task.strip():
        raise ValueError(f'Task {index + 1} cannot be empty.')
    
    notes = notes.model_copy(deep=True)
    item = notes.action_items[index]
    notes.action_items[index] = ActionItem(**{**item.model_dump(), 'task': task, 'owner': owner, 'deadline': deadline})
    return notes


def add_action_item(notes: MeetingNotes) -> MeetingNotes:
    """Add a new action item with sensible defaults.
    
    Args:
        notes: The original meeting notes.
    
    Returns:
        A new MeetingNotes instance with a new ActionItem appended.
    """
    return notes.model_copy(update={'action_items': notes.action_items + [ActionItem(task='New action item')]})


def delete_action_item(notes: MeetingNotes, item_id: str) -> MeetingNotes:
    """Delete an action item by its ID.
    
    Args:
        notes: The original meeting notes.
        item_id: The ID of the action item to delete.
    
    Returns:
        A new MeetingNotes instance without the deleted action item.
        If no item with that ID exists, returns a copy of the original notes unchanged.
    """
    return notes.model_copy(update={'action_items': [a for a in notes.action_items if a.id != item_id]})


def move_action_item(notes: MeetingNotes, item_id: str, step: int) -> MeetingNotes:
    """Move an action item up or down by one position.
    
    Args:
        notes: The original meeting notes.
        item_id: The ID of the action item to move.
        step: -1 to move up (towards index 0), +1 to move down (towards end).
    
    Returns:
        A new MeetingNotes instance with the action item moved.
        If the item is at the edge or the step would go past an edge, no change occurs.
    """
    items = list(notes.action_items)
    try:
        i = next(idx for idx, a in enumerate(items) if a.id == item_id)
    except StopIteration:
        return notes.model_copy(deep=True)
    
    j = i + step
    if 0 <= j < len(items):
        items[i], items[j] = items[j], items[i]
    
    return notes.model_copy(update={'action_items': items})
