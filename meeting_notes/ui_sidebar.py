import streamlit as st

from meeting_notes.clients import make_client
from meeting_notes.model_choice import choose_model, no_models_message
from meeting_notes.errors import friendly_error


def render_sidebar(client):
    """Render the sidebar with model selection and timeout settings."""
    try:
        models = client.list_models()
    except Exception as e:
        st.sidebar.warning(friendly_error(e))
        models = []
    else:
        if not models:
            st.sidebar.warning(no_models_message())

    if models:
        preferred_model = choose_model(models)
        index = models.index(preferred_model) if preferred_model else 0
        model_value = models[index] if index < len(models) else models[0]

        selected_model = st.sidebar.selectbox(
            'Ollama model',
            options=models,
            index=index,
            help='Select the Ollama model to use for generating notes'
        )
    else:
        selected_model = st.sidebar.selectbox(
            'Ollama model',
            options=[],
            index=None,
            placeholder='No model available',
            help='No Ollama models are currently installed'
        )

    if not any(m.startswith('gemma4') for m in models):
        st.sidebar.caption('Tip: for the best results run ollama pull gemma4:e4b')

    timeout_value = st.sidebar.number_input(
        'Timeout (seconds)',
        min_value=10,
        max_value=900,
        value=300,
        help='Maximum time in seconds to wait for the model response'
    )

    with st.sidebar.expander('How it works'):
        st.markdown('''
            1. We paste your meeting transcript here.
            2. Ollama processes it locally on this computer.
            3. Your data never leaves this machine.
        ''')

    return {'model': selected_model, 'timeout': timeout_value}


def help_links():
    """Return Markdown links to documentation pages on GitHub."""
    base_url = "https://github.com/Venil-Chand/meeting-notes-ai/blob/main/docs/"
    pages = ["user-guide.md", "troubleshooting.md", "privacy.md"]
    links = "\n".join(f"[{page}]({base_url}{page})" for page in pages)
    return f"### Help\n\n{links}"
