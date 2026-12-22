import streamlit as st

from meeting_notes.clients import make_client
from meeting_notes.model_choice import choose_model
from meeting_notes.errors import friendly_error


def render_sidebar(client):
    """Render the sidebar with model selection and timeout settings."""
    try:
        models = client.list_models()
    except Exception as e:
        st.sidebar.warning(friendly_error(e))
        models = []

    if models:
        preferred_model = choose_model(models)
        index = models.index(preferred_model) if preferred_model else 0
        model_value = models[index] if index < len(models) else models[0]
        
        selected_model = st.sidebar.selectbox(
            'Ollama model', 
            options=models, 
            index=index,
            help='Select which Ollama model to use for generating meeting notes.'
        )
    else:
        selected_model = st.sidebar.selectbox(
            'Ollama model', 
            options=['fake-model'], 
            index=0,
            help='Select the model to use. When no real models are available, this defaults to a fake model for testing.'
        )

    timeout_value = st.sidebar.number_input(
        'Timeout (seconds)', 
        min_value=10, 
        max_value=900, 
        value=300,
        help='Set the maximum time in seconds to wait for the model to respond before timing out.'
    )

    with st.sidebar.expander('How it works'):
        st.markdown('''
            1. We paste or upload your meeting transcript here.
            2. Ollama processes the text locally on this computer.
            3. Your data never leaves this machine and stays private.
        ''')

    return {'model': selected_model, 'timeout': timeout_value}
