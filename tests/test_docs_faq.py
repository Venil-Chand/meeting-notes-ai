

def test_faq_heading_exists():
    text = open("docs/faq.md", encoding="utf-8").read()
    lines = text.splitlines()
    assert "# Frequently asked questions" in lines, "the heading must stand on a line of its own"


def test_faq_has_enough_questions_and_topics():
    text = open("docs/faq.md", encoding="utf-8").read()
    lines = text.splitlines()
    qs = [l for l in lines if l.startswith("## ") and l.rstrip().endswith("?")]
    assert len(qs) >= 6, "at least six questions"
    assert "internet" in text.lower(), "must mention internet"
    assert "language" in text.lower(), "must mention language"
    assert "sidebar" in text, "say that another model is chosen in the box Ollama model in the sidebar"


def test_faq_sentences_format():
    text = open("docs/faq.md", encoding="utf-8").read()
    lines = text.splitlines()
    for line in lines:
        words = line.lstrip("-*0123456789. ")
        if words and not line.startswith(("#", "|")):
            assert words[0].isupper(), "write complete sentences, one paragraph on one line, with a capital letter first"
            assert line.rstrip()[-1] in ".:!?", "with a full stop at the end"
