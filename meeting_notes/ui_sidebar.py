import streamlit as st
from meeting_notes.errors import friendly_error

from meeting_notes.model_choice import choose_model


def render_sidebar(client):
    """Render the sidebar with model selection and timeout settings."""
    try:
        models = client.list_models()
    except Exception as e:
        st.sidebar.warning(friendly_error(e))
        models = []

    selected_model = choose_model(models)
    
    if models:
        index = models.index(selected_model)
        model_select = st.sidebar.selectbox(
            'Ollama model',
            options=models,
            index=index
        )
        timeout = st.sidebar.number_input(
            'Timeout (seconds)',
            min_value=10,
            max_value=900,
            value=120
        )
        return {'model': model_select, 'timeout': timeout}
    else:
        st.sidebar.selectbox('Ollama model', options=[], index=None)
        st.sidebar.number_input(
            'Timeout (seconds)',
            min_value=10,
            max_value=900,
            value=120
        )
        return {'model': None, 'timeout': 120}
