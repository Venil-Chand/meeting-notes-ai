import streamlit as st
from typing import Any, Optional

from meeting_notes.decisions import missed_decisions
from meeting_notes.quotes import quote_speaker
from meeting_notes.render import count_label, format_action_item, SECTION_HELP
from meeting_notes.summary_checks import summary_warnings


def unassigned_message(notes: Any) -> str | None:
    n = sum(a.owner == 'Unassigned' for a in notes.action_items)
    if n == 1:
        return '1 action item has no clear owner.'
    if n > 1:
        return f'{n} action items have no clear owner.'
    return None


def quote_caption(quote: str, transcript: Optional[str]) -> str:
    """Return the caption text for a quote, optionally appending the speaker."""
    speaker = quote_speaker(quote, transcript) if transcript else None
    if speaker:
        return f'"{quote}" — {speaker}'
    return f'"{quote}"'


def render_results(notes: Any, transcript: str = '') -> None:
    d = notes.model_dump()

    with st.container(key='summary'):
        st.subheader('Summary')
        st.markdown(d['summary'])

    for w in getattr(notes, 'warnings', []):
        st.warning(w)

    if transcript and d['summary']:
        for warning in summary_warnings(d['summary'], transcript):
            st.warning(warning)

    if not (notes.decisions or notes.action_items or notes.open_questions):
        st.info('No decisions, action items or open questions were found in this transcript.')

    message = unassigned_message(notes)
    if message:
        st.warning(message)

    if getattr(notes, 'not_decided', None):
        with st.expander('Proposals not agreed'):
            for item in notes.not_decided:
                st.markdown(f'- {item.text}')

    for title, key in [('Decisions', 'decisions'), ('Action items', 'action_items'), ('Open questions', 'open_questions')]:
        with st.container(key=key):
            st.subheader(title, help=SECTION_HELP[title])
            one = key[:-1].replace('_', ' ')
            st.caption(count_label(len(d[key]), one, one + 's'))
            for item in d[key]:
                if key == 'action_items':
                    st.markdown('- ' + format_action_item(item))
                else:
                    st.markdown('- ' + item['text'])
                if item.get('quote'):
                    st.caption(quote_caption(item['quote'], transcript))

            if key == 'decisions' and transcript:
                for sentence in missed_decisions(notes, transcript):
                    st.info(f'This sounds like a decision, but it is not in the list: \u201c{sentence}\u201d')
