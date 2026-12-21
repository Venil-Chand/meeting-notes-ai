import streamlit as st

from meeting_notes.clients import make_client
from meeting_notes.model_choice import choose_model


def render_sidebar(client):
    """Render the sidebar with model selection and timeout settings."""
    try:
        models = client.list_models()
    except Exception as e:
        st.sidebar.warning(f'Ollama is not running: {e}')
        models = []

    if models:
        selected_model = choose_model(models)
        if selected_model is None:
            selected_model = models[0]
        model_name = selected_model
    else:
        model_name = "fake-model"

    st.sidebar.selectbox(
        "Ollama model",
        options=models,
        index=models.index(model_name) if models else 0,
        key="ollama_model_select"
    )

    timeout_value = st.sidebar.number_input(
        "Timeout (seconds)",
        min_value=10,
        max_value=900,
        value=120,
        key="timeout_input"
    )

    return {'model': model_name, 'timeout': timeout_value}
