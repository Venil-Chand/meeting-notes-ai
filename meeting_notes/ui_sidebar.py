import streamlit as st
from meeting_notes.errors import friendly_error

from meeting_notes.model_choice import choose_model, no_models_message
import meeting_notes


def help_links() -> str:
    """Return a single line of Markdown with links to User guide, Troubleshooting and Privacy."""
    return (
        f"[User guide](https://github.com/Venil-Chand/meeting-notes-ai/blob/main/docs/user-guide.md), "
        f"[Troubleshooting](https://github.com/Venil-Chand/meeting-notes-ai/blob/main/docs/troubleshooting.md), "
        f"[Privacy](https://github.com/Venil-Chand/meeting-notes-ai/blob/main/docs/privacy.md)"
    )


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

    # Suggest Gemma 4 when it is not installed
    if models and not any(m.startswith('gemma4') for m in models):
        st.sidebar.caption('Tip: for the best results run ollama pull gemma4:e4b')

    selected_model = choose_model(models)

    with st.sidebar.expander('How it works'):
        st.markdown("""
        1. Choose a transcript.
        2. Ollama writes the notes while the words stay on this computer.
        3. Compare the notes with the quotes, edit and download them.
        """)

    if not models:
        st.sidebar.selectbox('Ollama model', options=[], index=None, placeholder='No model available', help='Select the Ollama model to use for processing')
        st.sidebar.number_input(
            'Timeout (seconds)',
            min_value=10,
            max_value=900,
            value=300,
            help='Set the maximum time in seconds to wait for a response from the Ollama server'
        )
        chosen = None
    else:
        index = models.index(selected_model)
        model_select = st.sidebar.selectbox(
            'Ollama model',
            options=models,
            index=index,
            help='Select the Ollama model to use for processing'
        )
        timeout = st.sidebar.number_input(
            'Timeout (seconds)',
            min_value=10,
            max_value=900,
            value=300,
            help='Set the maximum time in seconds to wait for a response from the Ollama server'
        )
        st.sidebar.markdown(help_links())
        chosen = model_select

    with st.sidebar.expander('About'):
        st.markdown(f'- Version {meeting_notes.__version__}\n- Model: {chosen or "none selected"}\n- Transcripts stay on this computer.')

    return {'model': chosen, 'timeout': 300 if not models else timeout}
