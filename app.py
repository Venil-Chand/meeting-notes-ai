import os

import streamlit as st

from meeting_notes.samples import sample_names, SAMPLES

st.title('Meeting Notes AI')
st.caption('Runs on your computer. Choose a sample transcript to view.')

name = st.selectbox('Sample transcript', sample_names())
st.text_area('Transcript', SAMPLES[name], disabled=True)

import meeting_notes
st.sidebar.caption(f'Version {meeting_notes.__version__}. Transcripts stay on this computer.')
