import os
import sys
from pathlib import Path


from streamlit.testing.v1 import AppTest

sys.path.insert(0, str(Path(__file__).parent.parent))
from meeting_notes.samples import sample_names


def test_sample_end_to_end(monkeypatch):
    monkeypatch.setenv('MEETING_NOTES_FAKE_MODEL', '1')
    app_path = os.path.abspath('app.py')
    
    for name in sample_names():
        at = AppTest.from_file(app_path).run(timeout=60)
        
        selectbox = [s for s in at.selectbox if s.label == 'Sample transcript']
        assert len(selectbox) > 0, f"Select box for 'Sample transcript' not found for sample {name}"
        selectbox[0].set_value(name).run(timeout=60)
        
        use_button = [b for b in at.button if b.label == 'Use this sample']
        assert len(use_button) > 0, f"Button 'Use this sample' not found for sample {name}"
        use_button[0].click().run(timeout=60)
        
        generate_button = [b for b in at.button if b.label == 'Generate notes']
        assert len(generate_button) > 0, f"Button 'Generate notes' not found for sample {name}"
        generate_button[0].click().run(timeout=60)
        
        assert not at.exception, name
        assert at.session_state['notes'].summary, name
