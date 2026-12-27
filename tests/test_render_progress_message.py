import os
from streamlit.testing.v1 import AppTest
from meeting_notes.render import progress_message

def test_progress_message_texts():
    assert progress_message("gemma4:e4b") == "Generating notes with gemma4:e4b. This can take a minute on a laptop."
    assert progress_message("gemma4:e4b", 2, 3) == "Generating notes with gemma4:e4b: part 2 of 3."

def test_app_uses_progress_message():
    code = open("app.py", encoding="utf-8").read().splitlines()
    assert any("progress_message(" in line for line in code), "use progress_message in app.py"
    spinner = [i for i, line in enumerate(code) if "with st.spinner(" in line][0]
    bars = [i for i, line in enumerate(code) if "st.empty()" in line]
    assert bars, "bar = st.empty() takes the place of bar = st.progress(0.0) in app.py"
    assert min(abs(i - spinner) for i in bars) <= 15, f"the progress bar, st.empty() in line {bars[0] + 1} of app.py, stands far from the button 'Generate notes'. Delete it and its function there; it belongs next to with st.spinner( in line {spinner + 1}"

def test_app_progress_bar_behavior():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    import meeting_notes.render as render
    said, real = [], render.progress_message
    render.progress_message = lambda *args, **kwargs: said.append(real(*args, **kwargs)) or said[-1]
    at = AppTest.from_file(os.path.abspath("app.py"))
    
    def texts_for(transcript):
        said.clear()
        at.session_state["transcript"] = transcript
        at.run(timeout=60)
        [b for b in at.button if b.label == "Generate notes"][0].click().run(timeout=60)
        assert not (errors := [e.message for e in at.exception]), errors
        assert not at.error, f"the app shows an error after 'Generate notes': {[e.value for e in at.error]}"
        assert at.session_state["notes"].action_items
        return set(said)
    
    promise = "Priya: I'll check the pricing page by Friday."
    start = "Generating notes with fake-model. This can take a minute on a laptop."
    import re
    try:
        assert texts_for(promise) == {start}, f"a short meeting shows only the spinner text: {said}"
        assert not at.get("progress"), "a short meeting still shows a progress bar: write st.empty() instead of st.progress(0.0)"
        texts_for("Alex: We looked at the numbers of the last month together.\n" * 300 + promise)
        part = re.fullmatch(r"Generating notes with fake-model: part (\d+) of (\d+)\.", said[-1])
        assert start in said and part and part[1] == part[2] != "1", f"a long meeting ends with 'part N of N': {said}"
        assert at.get("progress") or "@st.dialog(" in open("app.py", encoding="utf-8").read(), "a long meeting shows a progress bar: bar.progress(...)"
    finally:
        render.progress_message = real
