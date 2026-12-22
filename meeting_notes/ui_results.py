import streamlit as st
from typing import Any

from meeting_notes.summary_checks import summary_warnings
from meeting_notes.quotes import quote_speaker


def render_results(notes: Any, transcript: str = '') -> None:
    """Render the meeting notes results in Streamlit.

    Shows a subheader per section, each line as a Markdown bullet, and
    each non-empty quote as an st.caption under its item.
    
    Also shows warnings about unsupported numbers, unknown names, and overstated claims
    when a transcript is provided and the summary is not empty.
    """
    d = notes.model_dump()

    # Summary
    st.subheader('Summary')
    st.markdown(d['summary'])

    # Show evidence warnings (missing quotes) under the summary
    for w in getattr(notes, 'warnings', []):
        st.warning(w)

    # Show other summary-related warnings if transcript is given and summary is not empty
    if transcript and d['summary']:
        for warning in summary_warnings(d['summary'], transcript):
            st.warning(warning)

    # Check if all lists are empty
    if not (d['decisions'] or d['action_items'] or d['open_questions']):
        st.info('No decisions, action items or open questions were found in this transcript.')

    # Decisions
    st.subheader('Decisions')
    for item in d['decisions']:
        st.markdown('- ' + item['text'])
        if item.get('quote'):
            st.caption(quote_caption(item['quote'], transcript))

    # Action items
    n = sum(a.owner == 'Unassigned' for a in notes.action_items)
    warning = unassigned_message(notes)
    if warning:
        st.warning(warning)
    
    st.subheader('Action items')
    for item in d['action_items']:
        formatted = format_action_item(item)
        st.markdown('- ' + formatted)
        if item.get('quote'):
            st.caption(quote_caption(item['quote'], transcript))

    # Open questions
    st.subheader('Open questions')
    for item in d['open_questions']:
        st.markdown('- ' + item['text'])
        if item.get('quote'):
            st.caption(quote_caption(item['quote'], transcript))

    # Proposals not decided
    if getattr(notes, 'not_decided', None):
        with st.expander('Proposals not decided'):
            for d_item in notes.not_decided:
                st.markdown(f'- {d_item.text}')


def quote_caption(quote: str, transcript: str) -> str:
    """Return the caption text for a quote, optionally including the speaker.

    Args:
        quote: The quoted text.
        transcript: The meeting transcript to find the speaker in.

    Returns:
        The quote wrapped in quotes, followed by ' — <speaker>' if the speaker is found.
    """
    speaker = quote_speaker(quote, transcript) if transcript else None
    base = f'"{quote}"'
    return f'{base} — {speaker}' if speaker else base


def format_action_item(item: dict[str, Any]) -> str:
    """Format an action item for display."""
    return f"{item['task']} — Owner: {item['owner']}; Deadline: {item['deadline']}"


def unassigned_message(notes: Any) -> str | None:
    """Return a warning message if there are unassigned action items.

    Returns:
        A string like 'N action items have no clear owner.' or None if all are assigned.
    """
    n = sum(a.owner == 'Unassigned' for a in notes.action_items)
    if n == 0:
        return None
    if n == 1:
        return "1 action item has no clear owner."
    return f"{n} action items have no clear owner."
