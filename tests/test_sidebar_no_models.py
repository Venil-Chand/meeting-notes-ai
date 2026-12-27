from streamlit.testing.v1 import AppTest


def empty():
    import streamlit as st
    from meeting_notes.ui_sidebar import render_sidebar
    
    class Client:
        def list_models(self):
            return []
    
    st.session_state["settings"] = render_sidebar(Client())


def offline():
    import streamlit as st
    from meeting_notes.ollama_client import OllamaUnavailable
    from meeting_notes.ui_sidebar import render_sidebar
    
    class Client:
        def list_models(self):
            raise OllamaUnavailable("not running")
    
    st.session_state["settings"] = render_sidebar(Client())


def test_empty_models_shows_pull_command():
    at = AppTest.from_function(empty).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    shown = [w.value for w in at.sidebar.warning]
    assert len(shown) == 1 and "ollama pull gemma4:e4b" in shown[0], f"page empty(): exactly one warning, with the words 'ollama pull gemma4:e4b', not {shown}; no_models_message() stands only in the else part directly below the except part"
    offered = [o for s in at.sidebar.selectbox for o in s.options]
    assert offered == [] and at.session_state["settings"]["model"] is None, offered


def test_offline_shows_start_ollama():
    at = AppTest.from_function(offline).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    shown = [w.value for w in at.sidebar.warning]
    assert len(shown) == 1 and "Start Ollama" in shown[0], f"page offline(): exactly one warning, with the words 'Start Ollama', not {shown}"
    offered = [o for s in at.sidebar.selectbox for o in s.options]
    assert offered == [] and at.session_state["settings"]["model"] is None, offered
