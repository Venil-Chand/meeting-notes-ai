import streamlit as st
from meeting_notes.export_md import markdown_download
import datetime
from meeting_notes.editing import lines_to_questions, lines_to_decisions, items_to_lines, update_action_item, add_action_item, delete_action_item, move_action_item
from meeting_notes.models import MeetingNotes
from meeting_notes.export_csv import action_items_to_csv_bytes, csv_filename


def render_editor(notes: MeetingNotes) -> None:
    notes = st.session_state['notes']

    if st.session_state.get('generated_notes') not in (None, notes):
        st.caption('You changed these notes.')

    title = st.text_input('Meeting title', 'Meeting notes')
    day = st.date_input('Meeting date', datetime.date.today())

    text = st.text_area('Summary', notes.summary, height='content')
    new = notes.model_copy(update={'summary': text.strip()})
    if new != notes:
        st.session_state['notes'] = new
        st.rerun()

    text = st.text_area('Decisions (one per line)', items_to_lines(notes.decisions), height='content')
    new = notes.model_copy(update={'decisions': lines_to_decisions(text, notes.decisions)})
    if new != notes:
        st.session_state['notes'] = new
        st.rerun()

    text = st.text_area('Open questions (one per line)', items_to_lines(notes.open_questions), height='content')
    new = notes.model_copy(update={'open_questions': lines_to_questions(text, notes.open_questions)})
    if new != notes:
        st.session_state['notes'] = new
        st.rerun()

    for i, item in enumerate(notes.action_items):
        t = st.text_input(f'Task {i + 1}', item.task)
        o = st.text_input(f'Owner {i + 1}', item.owner)
        d = st.text_input(f'Deadline {i + 1}', item.deadline)
        if item.quote:
            st.caption(item.quote)

        try:
            new = update_action_item(notes, i, t, o, d)
        except ValueError as e:
            st.error(str(e))
        else:
            if new != notes:
                st.session_state['notes'] = new
                st.rerun()

        key = f'delete_{item.id}'
        if st.button(f'Delete action item {i + 1}', key=key):
            st.session_state['last_deleted'] = (i, item)
            st.session_state['notes'] = delete_action_item(notes, item.id)
            st.rerun()

        if i > 0 and st.button(f'Move action item {i + 1} up', key=f'up_{item.id}'):
            st.session_state['notes'] = move_action_item(st.session_state['notes'], item.id, -1)
            st.rerun()

        if i < len(notes.action_items) - 1 and st.button(f'Move action item {i + 1} down', key=f'down_{item.id}'):
            st.session_state['notes'] = move_action_item(st.session_state['notes'], item.id, 1)
            st.rerun()

    if st.button('Add action item'):
        st.session_state['notes'] = add_action_item(notes)
        st.rerun()

    if st.button('Reset to generated notes') and st.session_state.get('generated_notes'):
        st.session_state.pop('last_deleted', None)
        st.session_state['notes'] = st.session_state['generated_notes'].model_copy(deep=True)
        st.rerun()

    if st.button('Undo delete') and st.session_state.get('last_deleted'):
        i, item = st.session_state.pop('last_deleted')
        notes_list = list(notes.action_items)
        notes_list.insert(i, item)
        new = notes.model_copy(update={'action_items': notes_list})
        st.session_state['notes'] = new
        st.rerun()

    text, name = markdown_download(st.session_state['notes'], title, day)
    downloads = st.popover('Download', key='downloads', on_change='rerun')
    downloads.download_button('Download notes (Markdown)', text, file_name=name, mime='text/markdown')
    downloads.download_button('Download action items (CSV)', action_items_to_csv_bytes(st.session_state['notes'].action_items), file_name=csv_filename(title, day), mime='text/csv')

    st.session_state['export_names'] = {
        'markdown': name,
        'csv': csv_filename(title, day)
    }
