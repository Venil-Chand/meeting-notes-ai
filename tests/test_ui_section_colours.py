def test_t0211_21():
    from streamlit.testing.v1 import AppTest
    from meeting_notes.look import RULES, page_style


    def css(selector):
        assert selector in RULES, f"RULES has no entry for {selector!r}, only {list(RULES)}"
        return {k.strip().lower(): " ".join(v.lower().split()) for k, _, v in (d.partition(":") for d in RULES[selector].split(";")) if k.strip()}


    def back(selector):
        d = css(selector)
        return d.get("background", d.get("background-color", ""))


    def page():
        from meeting_notes.models import MeetingNotes
        from meeting_notes.ui_results import render_results
        render_results(MeetingNotes(summary="Prices.", decisions=[{"text": "Launch on Tuesday", "quote": "We agreed on Tuesday."}],
                                    action_items=[{"task": "Send the slides", "owner": "Ben"}], open_questions=[{"text": "Who pays?"}]))


    at = AppTest.from_function(page).run(timeout=60)


    def boxes(block):
        for child in getattr(block, "children", {}).values():
            if str(getattr(getattr(child, "proto", None), "id", "")).split("-")[-1] in ("summary", "decisions", "action_items", "open_questions"):
                yield child.proto.id.split("-")[-1], child
            yield from boxes(child)


    found = dict(boxes(at.main))
    assert list(found) == ["summary", "decisions", "action_items", "open_questions"], f"these keyed containers were found: {list(found)}"

    for key, heading, words in (("summary", "Summary", "Prices."), ("decisions", "Decisions", "Launch on Tuesday"), ("action_items", "Action items", "Send the slides"), ("open_questions", "Open questions", "Who pays?")):
        assert [h.value for h in found[key].get("subheader")] == [heading] and any(words in m.value for m in found[key].markdown), f"with st.container(key='{key}'): holds the heading {heading!r} and, indented below it, all other lines of that section"

    for key, pen in {"decisions": "#9ff0b4", "action_items": "#ffe14d", "open_questions": "#ffb0d0"}.items():
        head = f".st-key-{key} h3"
        assert back(head) == pen and css(head)["color"] == "#1d2450", (head, RULES[head])
        assert pen in css(f".st-key-{key} li").get("border-left", "") and "none" in css(f".st-key-{key} ul")["list-style"], f"{key}: border-left of li needs the colour {pen}, list-style of ul needs none"
        assert "serif" in css(f'.st-key-{key} [data-testid="stCaptionContainer"] p')["font-family"], f"{key}: the quotes need the font-family 'Source Serif', Georgia, serif"

    assert css(".st-key-summary p")["font-size"] == "1.25rem" and page_style().count("{") == len(RULES)
