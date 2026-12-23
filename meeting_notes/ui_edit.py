import datetime
import streamlit as st
from meeting_notes.export_md import markdown_download
from meeting_notes.export_csv import slugify, csv_filename
from meeting_notes.models import MeetingNotes
from meeting_notes.editing import items_to_lines, lines_to_decisions, lines_to_questions, update_action_item, add_action_item, delete_action_item, move_action_item


def action_items_to_csv_bytes(items: list, include_quote: bool = True, transcript: str | None = None) -> bytes:
    from meeting_notes.export_csv import action_items_to_csv
    csv_text = action_items_to_csv(items, include_quote=include_quote, transcript=transcript)
    return csv_text.encode('utf-8-sig')


def render_editor(notes: MeetingNotes) -> None:
    notes = st.session_state['notes']

    title_input = st.text_input('Meeting title', value=st.session_state.get('title', 'Meeting notes'), help='Enter a descriptive title for this meeting')
    day_input = st.date_input('Meeting date', datetime.date.today(), help='Select the date of the meeting')
    st.session_state['title'] = title_input
    st.session_state['day'] = day_input

    new_summary = st.text_area('Summary', notes.summary, height=100, help='Write a brief summary of what was discussed in this meeting')
    if new_summary != notes.summary:
        st.session_state['edited'] = True
        st.session_state['notes'] = notes.model_copy(update={'summary': new_summary.strip()})

    for i, item in enumerate(notes.action_items):
        task_column, owner_column, deadline_column = st.columns([3, 1, 1])
        t = task_column.text_input(f'Task {i + 1}', item.task, help='Describe the action item or task that needs to be completed')
        o = owner_column.text_input(f'Owner {i + 1}', item.owner, help='Enter the name of the person responsible for this task')
        d = deadline_column.text_input(f'Deadline {i + 1}', item.deadline, help='Set a deadline for completing this action item')
        st.caption(item.quote)

        if t != item.task or o != item.owner or d != item.deadline:
            try:
                st.session_state['edited'] = True
                st.session_state['notes'] = update_action_item(notes, i, t, o, d)
            except ValueError as e:
                st.error(str(e))

        delete_button = st.button(f'Delete action item {i + 1}', key=f'delete_{item.id}', help='Remove this action item from the list')

        if i > 0 and st.button(f'Move action item {i + 1} up', key=f'up_{item.id}', help='Move this action item one position higher in the list'):
            st.session_state['notes'] = move_action_item(st.session_state['notes'], item.id, -1)
            st.rerun()

        if i < len(notes.action_items) - 1 and st.button(f'Move action item {i + 1} down', key=f'down_{item.id}', help='Move this action item one position lower in the list'):
            st.session_state['notes'] = move_action_item(st.session_state['notes'], item.id, 1)
            st.rerun()

        if delete_button:
            st.session_state['last_deleted'] = (i, item)
            st.session_state['notes'] = delete_action_item(st.session_state['notes'], item.id)
            st.rerun()

    undo_delete_button = st.session_state.get('last_deleted') and st.button('Undo delete', help='Restore the deleted action item to its previous position')
    if undo_delete_button and 'last_deleted' in st.session_state:
        i, item = st.session_state['last_deleted']
        items = notes.action_items
        items.insert(i, item)
        del st.session_state['last_deleted']
        st.session_state['notes'] = notes.model_copy(update={'action_items': items})
        st.rerun()

    add_button = st.button('Add action item', help='Create a new blank action item to be filled in')
    if add_button:
        st.session_state['notes'] = add_action_item(st.session_state['notes'])
        st.rerun()


    decisions_text = st.text_area('Decisions (one per line)', items_to_lines(notes.decisions), height=150, help='List the key decisions made during the meeting, one per line')
    if decisions_text != items_to_lines(notes.decisions):
        new_decisions = lines_to_decisions(decisions_text, notes.decisions)
        notes = notes.model_copy(deep=True)
        notes.decisions = new_decisions
        st.session_state['edited'] = True
        st.session_state['notes'] = notes

    questions_text = st.text_area('Open questions (one per line)', items_to_lines(notes.open_questions), height=150, help='List any unresolved questions or topics that need follow-up, one per line')
    if questions_text != items_to_lines(notes.open_questions):
        new_questions = lines_to_questions(questions_text, notes.open_questions)
        notes = notes.model_copy(deep=True)
        notes.open_questions = new_questions
        st.session_state['edited'] = True
        st.session_state['notes'] = notes

    if st.session_state.get('generated_notes') not in (None, st.session_state['notes']) and st.button('Reset to generated notes', help='Discard your edits and restore the originally generated notes'):
        if st.session_state.get('generated_notes'):
            st.session_state['notes'] = st.session_state['generated_notes'].model_copy(deep=True)
            st.rerun()

    text, name = markdown_download(st.session_state['notes'], st.session_state['title'], st.session_state['day'])
    st.download_button('Download notes (Markdown)', text, file_name=name, mime='text/markdown')

    csv_filename_value = csv_filename(st.session_state['title'], st.session_state['day'])
    csv_data = action_items_to_csv_bytes(st.session_state['notes'].action_items)
    st.download_button('Download action items (CSV)', csv_data, file_name=csv_filename_value, mime='text/csv')

    st.session_state['export_names'] = {
        'markdown': name,
        'csv': csv_filename_value
    }
