import streamlit as st

from meeting_notes.samples import sample_names, SAMPLES

st.title('Meeting Notes AI')
st.caption('Runs on your computer. Your transcripts are not sent to an online service.')
name = st.selectbox('Sample transcript', sample_names())
st.text_area('Transcript', SAMPLES[name], disabled=True)
