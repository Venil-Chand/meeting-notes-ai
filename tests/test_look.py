import pytest
from meeting_notes.look import RULES, page_style


def css(selector):
    assert selector in RULES, f"RULES has no entry for {selector!r}, only {list(RULES)}"
    return {k.strip().lower(): " ".join(v.lower().split()) for k, _, v in (d.partition(":") for d in RULES[selector].split(";")) if k.strip()}


def back(selector):
    d = css(selector)
    return d.get("background", d.get("background-color", ""))


@pytest.mark.parametrize("selector, colour", [
    ("mark.decision", "#9ff0b4"),
    ("mark.action", "#ffe14d"),
    ("mark.question", "#ffb0d0"),
    (".talk", "#ffffff")
])
def test_back(selector, colour):
    assert back(selector) in (colour, colour.replace("#ffffff", "#fff")), (selector, back(selector))


def test_dark_ink():
    assert css("mark")["color"] == css(".talk")["color"] == "#1d2450", "dark ink on every colour, also when the browser is set to dark"


def test_mark_box_decoration_break_and_border_radius():
    assert css("mark")["box-decoration-break"] == css("mark")["-webkit-box-decoration-break"] == "clone" and "/" in css("mark")["border-radius"]


def test_talk_p_grid():
    assert css(".talk p")["display"] == "grid" and css(".talk p")["grid-template-columns"] == "4.5rem 1fr"
