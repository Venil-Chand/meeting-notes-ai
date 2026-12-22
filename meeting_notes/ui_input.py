import streamlit as st

from meeting_notes.inputs import decode_upload, validate_transcript, describe_transcript
from meeting_notes.samples import SAMPLES


def read_upload(file) -> str:
    """Read and validate an uploaded file."""
    return validate_transcript(decode_upload(file.getvalue()))


def set_transcript(text: str) -> None:
    """Store a transcript, clearing old notes if the text differs from the current one."""
    current = st.session_state.get('transcript')
    if current != text:
        st.session_state['notes'] = None
    st.session_state['transcript'] = text


def use_sample_button(name: str) -> None:
    """Render a button to use the selected sample transcript."""
    if st.button('Use this sample'):
        text = validate_transcript(SAMPLES[name])
        set_transcript(text)
        st.success(describe_transcript(text))


def render_input() -> None:
    """Render the input section for pasting or uploading a transcript."""
    source = st.radio(
        'Transcript source',
        ['Paste', 'Upload a file', 'Try a sample'],
        index=2,
        help='Choose how to provide the meeting transcript text.'
    )

    if source == 'Paste':
        text_area = st.text_area(
            'Meeting transcript', 
            height=300,
            help='Paste your full meeting transcript here. The app will process it to extract decisions and action items.'
        )
        use_button = st.button('Use this transcript')
        
        if use_button:
            try:
                validated_text = validate_transcript(text_area)
                set_transcript(validated_text)
                st.success(describe_transcript(validated_text))
            except ValueError as e:
                st.error(str(e))

    elif source == 'Upload a file':
        uploaded_file = st.file_uploader(
            'Upload a UTF-8 .txt file', 
            type=['txt'],
            help='Select a text file containing your meeting transcript.'
        )
        
        if uploaded_file is not None:
            try:
                text = read_upload(uploaded_file)
                set_transcript(text)
                st.success(describe_transcript(text))
            except ValueError as e:
                st.error(str(e))

    elif source == 'Try a sample':
        pass  # Leave existing sample picker in app.py as it is
