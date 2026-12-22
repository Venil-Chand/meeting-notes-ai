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
            index=index
        )
    else:
        selected_model = st.sidebar.selectbox(
            'Ollama model', 
            options=['fake-model'], 
            index=0
        )

    timeout_value = st.sidebar.number_input(
        'Timeout (seconds)', 
        min_value=10, 
        max_value=900, 
        value=300
    )

    return {'model': selected_model, 'timeout': timeout_value}
