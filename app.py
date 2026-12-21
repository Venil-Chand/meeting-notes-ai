import os

import streamlit as st

from meeting_notes.samples import sample_names, SAMPLES
import meeting_notes


def main():
    st.title("Meeting Notes AI")
    st.sidebar.caption(f"Version {meeting_notes.__version__}. Transcripts stay on this computer.")
    st.caption("Runs on your computer. No data is sent anywhere.")
    
    name = st.selectbox("Sample transcript", sample_names())
    st.text_area("Transcript", SAMPLES[name], disabled=True)


if __name__ == "__main__":
    main()
