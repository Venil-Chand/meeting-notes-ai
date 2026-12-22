from typing import List

from meeting_notes.models import Decision, OpenQuestion, ActionItem


def lines_to_decisions(text: str, previous: List[Decision]) -> List[Decision]:
    """Convert a multi-line text into a list of Decision objects.
    
    Each non-empty stripped line becomes one Decision. If the same text
    already exists in `previous`, reuse its quote; otherwise use an empty string.
    """
    quotes = {d.text: d.quote for d in previous}
    lines = text.splitlines()
    return [Decision(text=line.strip(), quote=quotes.get(line.strip(), '')) for line in lines if line.strip()]


def items_to_lines(items: List[Decision]) -> str:
    """Convert a list of Decision objects into a single string with each text on its own line."""
    return '\n'.join(item.text for item in items)


def lines_to_questions(text: str, previous: List[OpenQuestion]) -> List[OpenQuestion]:
    """Convert a multi-line text into a list of OpenQuestion objects.
    
    Each non-empty stripped line becomes one OpenQuestion. If the same text
    already exists in `previous`, reuse its quote; otherwise use an empty string.
    """
    quotes = {q.text: q.quote for q in previous}
    lines = text.splitlines()
    return [OpenQuestion(text=line.strip(), quote=quotes.get(line.strip(), '')) for line in lines if line.strip()]


def items_to_lines_questions(items: List[OpenQuestion]) -> str:
    """Convert a list of OpenQuestion objects into a single string with each text on its own line."""
    return '\n'.join(item.text for item in items)


def update_action_item(notes, index: int, task: str, owner: str, deadline: str):
    """Update an action item at the given index.
    
    Args:
        notes: MeetingNotes instance containing the action items.
        index: Index of the action item to update (0-based).
        task: New task description.
        owner: New owner name (blank -> 'Unassigned').
        deadline: New deadline (blank -> 'Not specified').
    
    Returns:
        A new MeetingNotes instance with the updated action item.
    
    Raises:
        ValueError: If the task is blank after stripping.
    """
    if not task.strip():
        raise ValueError(f'Task {index + 1} cannot be empty.')
    
    notes = notes.model_copy(deep=True)
    item = notes.action_items[index]
    
    new_item = ActionItem(
        task=task,
        owner=owner,
        deadline=deadline,
        quote=item.quote
    )
    
    notes.action_items[index] = new_item
    return notes


def add_action_item(notes):
    """Add a new action item with sensible defaults.
    
    Args:
        notes: MeetingNotes instance containing the action items.
    
    Returns:
        A new MeetingNotes instance with a new ActionItem appended.
    """
    from meeting_notes.models import ActionItem
    
    return notes.model_copy(update={'action_items': notes.action_items + [ActionItem(task='New action item')]})


def delete_action_item(notes, item_id: str):
    """Delete an action item by its ID.
    
    Args:
        notes: MeetingNotes instance containing the action items.
        item_id: The ID of the action item to delete.
    
    Returns:
        A new MeetingNotes instance without the deleted action item.
        If no item with the given ID exists, returns a copy of the original notes unchanged.
    """
    return notes.model_copy(update={'action_items': [a for a in notes.action_items if a.id != item_id]})


def move_action_item(notes, item_id: str, step: int):
    """Move an action item up or down by one position.
    
    Args:
        notes: MeetingNotes instance containing the action items.
        item_id: The ID of the action item to move.
        step: -1 to move up (towards index 0), +1 to move down (towards end).
    
    Returns:
        A new MeetingNotes instance with the action item moved, if possible.
        If the item is at the edge or no such item exists, returns a copy unchanged.
    """
    items = list(notes.action_items)
    
    try:
        i = next(idx for idx, item in enumerate(items) if item.id == item_id)
    except StopIteration:
        return notes.model_copy(deep=True)
    
    j = i + step
    if 0 <= j < len(items):
        items[i], items[j] = items[j], items[i]
    
    return notes.model_copy(update={'action_items': items})


def count_changes(generated: 'MeetingNotes', edited: 'MeetingNotes') -> int:
    """Count the number of fields that differ between two MeetingNotes instances.
    
    Compares summary, decisions, action_items, and open_questions field by field.
    For lists, counts differences in length (extra items) and text/field content changes.
    
    Args:
        generated: The original MeetingNotes instance.
        edited: The modified MeetingNotes instance.
    
    Returns:
        An integer count of changed fields.
    """
    count = 0
    
    # Check summary
    if generated.summary != edited.summary:
        count += 1
    
    # Check decisions - compare by text content, not by object identity
    gen_decisions = list(generated.decisions)
    ed_decisions = list(edited.decisions)
    
    # Build a mapping from text to decision for edited
    ed_decision_map = {d.text: d for d in ed_decisions}
    
    # Count missing items in edited (present in generated but not in edited)
    for gen_decision in gen_decisions:
        if gen_decision.text not in ed_decision_map:
            count += 1
    
    # Check content of existing decisions with same text
    for gen_decision in gen_decisions:
        if gen_decision.text in ed_decision_map:
            ed_decision = ed_decision_map[gen_decision.text]
            # Only check quote since text is the key
            if gen_decision.quote != ed_decision.quote:
                count += 1
    
    # Count extra items in edited (present in edited but not in generated)
    for ed_decision in ed_decisions:
        if ed_decision.text not in {d.text for d in gen_decisions}:
            count += 1
    
    # Check action_items - compare by task content since IDs are random
    gen_action_items = list(generated.action_items)
    ed_action_items = list(edited.action_items)
    
    # Build a mapping from task to action_item for edited
    ed_action_map = {}
    for item in ed_action_items:
        key = (item.task, item.owner, item.deadline)
        if key not in ed_action_map:
            ed_action_map[key] = []
        ed_action_map[key].append(item)
    
    # Count missing items in edited (present in generated but not in edited)
    for gen_item in gen_action_items:
        key = (gen_item.task, gen_item.owner, gen_item.deadline)
        if key not in ed_action_map:
            count += 1
    
    # Check content of existing action items with same task/owner/deadline
    for gen_item in gen_action_items:
        key = (gen_item.task, gen_item.owner, gen_item.deadline)
        if key in ed_action_map:
            # Find corresponding edited item
            for ed_item in ed_action_map[key]:
                # Check quote field
                if gen_item.quote != ed_item.quote:
                    count += 1
    
    # Count extra items in edited (present in edited but not in generated)
    for key, items in ed_action_map.items():
        if key not in {(a.task, a.owner, a.deadline) for a in gen_action_items}:
            count += len(items)
    
    # Check open_questions - compare by text content
    gen_questions = list(generated.open_questions)
    ed_questions = list(edited.open_questions)
    
    # Build a mapping from text to question for edited
    ed_question_map = {q.text: q for q in ed_questions}
    
    # Count missing items in edited (present in generated but not in edited)
    for gen_question in gen_questions:
        if gen_question.text not in ed_question_map:
            count += 1
    
    # Check content of existing questions with same text
    for gen_question in gen_questions:
        if gen_question.text in ed_question_map:
            ed_question = ed_question_map[gen_question.text]
            # Only check quote since text is the key
            if gen_question.quote != ed_question.quote:
                count += 1
    
    # Count extra items in edited (present in edited but not in generated)
    for ed_question in ed_questions:
        if ed_question.text not in {q.text for q in gen_questions}:
            count += 1
    
    return count
