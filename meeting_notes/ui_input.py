import streamlit as st

from meeting_notes.inputs import validate_transcript, describe_transcript


def read_upload(file):
    """Read and validate an uploaded file's content."""
    return validate_transcript(decode_upload(file.getvalue()))


def decode_upload(data: bytes) -> str:
    """Decode uploaded bytes as UTF-8 with optional BOM and normalise line endings."""
    try:
        text = data.decode('utf-8-sig')
    except UnicodeDecodeError:
        raise ValueError('This file is not UTF-8 text. Save it as UTF-8 and try again.')
    
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    return text


def render_input():
    source = st.radio(
        "Transcript source",
        ["Paste", "Upload a file", "Try a sample"],
        index=2
    )

    if source == "Paste":
        text_area = st.text_area("Meeting transcript")
        use_button = st.button("Use this transcript")
        
        if use_button:
            try:
                validated = validate_transcript(text_area)
                st.session_state["transcript"] = validated
                st.success(describe_transcript(validated))
            except ValueError as error:
                st.error(str(error))

    elif source == "Try a sample":
        pass  # Sample picker is handled in app.py

    elif source == "Upload a file":
        uploaded = st.file_uploader('Upload a UTF-8 .txt file', type=['txt'])
        
        if uploaded is not None:
            try:
                st.session_state['transcript'] = read_upload(uploaded)
                st.success(describe_transcript(st.session_state['transcript']))
            except ValueError as e:
                st.error(str(e))
