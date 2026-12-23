from evaluation.cases import load_cases


def test_long_meeting_line_count():
    c = {x.name: x for x in load_cases()}["long_meeting"]
    lines = [l for l in c.transcript.splitlines() if l.strip()]
    assert len(lines) >= 60


def test_long_meeting_speakers():
    c = {x.name: x for x in load_cases()}["long_meeting"]
    lines = [l for l in c.transcript.splitlines() if l.strip()]
    speakers = {l.split(":", 1)[0] for l in lines}
    assert len(speakers) >= 4


def test_long_meeting_action_items():
    c = {x.name: x for x in load_cases()}["long_meeting"]
    assert len(c.action_items) >= 4
