import streamlit as st
from meeting_notes.render import format_action_item


def render_results(notes):
    d = notes.model_dump()

    st.subheader('Summary')
    st.markdown(d['summary'])

    for title, key in (('Decisions', 'decisions'), ('Action items', 'action_items'), ('Open questions', 'open_questions')):
        st.subheader(title)
        for item in d[key]:
            if key == 'action_items':
                line = format_action_item(item)
            else:
                line = item['text']
            st.markdown('- ' + line)
            if item.get('quote'):
                st.caption(f'"{item["quote"]}"')
