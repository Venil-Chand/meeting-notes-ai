import streamlit as st

from meeting_notes.inputs import decode_upload, validate_transcript, describe_transcript
from meeting_notes.samples import get_sample


def set_transcript(text):
    """Update the transcript and clear old results if the text differs."""
    if st.session_state.get('transcript') != text:
        for key in ('notes', 'generated_notes', 'edited', 'last_deleted', 'last_error'):
            st.session_state.pop(key, None)
    st.session_state['transcript'] = text


def read_upload(file) -> str:
    """Read an uploaded file and return its validated transcript text."""
    return validate_transcript(decode_upload(file.getvalue()))


def use_sample_button(name):
    if st.button('Use this sample'):
        text = validate_transcript(get_sample(name))
        set_transcript(text)
        st.success(describe_transcript(text))


def render_input():
    source = st.radio('Transcript source', ['Paste', 'Upload a file', 'Try a sample'], index=2, key="source_radio", help='Select how you want to provide the meeting transcript')

    if source == 'Paste':
        with st.form('paste_form'):
            text = st.text_area('Meeting transcript', key=f"paste_{st.session_state.get('clearings', 0)}", help='Paste the full meeting transcript here')
            submitted = st.form_submit_button('Use this transcript')

        if submitted:
            try:
                validated_text = validate_transcript(text)
                set_transcript(validated_text)
                st.success(describe_transcript(validated_text))
            except ValueError as e:
                st.error(str(e))

    elif source == 'Upload a file':
        uploaded = st.file_uploader('Upload a UTF-8 text file', type=['txt', 'vtt', 'srt'], key=f"upload_{st.session_state.get('clearings', 0)}")
        if uploaded is not None:
            try:
                text = read_upload(uploaded)
                set_transcript(text)
                st.success(describe_transcript(text))
            except ValueError as e:
                st.error(str(e))

    return source
