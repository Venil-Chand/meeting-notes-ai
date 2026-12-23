
def test_choosing_model_doc_exists_and_has_table():
    text = open("docs/choosing-a-model.md", encoding="utf-8").read()
    assert "# Choosing a model" in text and text.count("|") >= 12

def test_choosing_model_doc_contains_required_terms():
    text = open("docs/choosing-a-model.md", encoding="utf-8").read()
    for needle in ("gemma4:e4b", "RAM", "licen", "CPU", "Ollama model"):
        assert needle in text, needle

def test_choosing_model_doc_has_correct_model_data():
    text = open("docs/choosing-a-model.md", encoding="utf-8").read()
    assert "gemma4:e4b" in text
    assert "qwen3.5:9b" in text
    assert "qwen3.5:4b" in text
    assert "Apache 2.0" in text
    assert "ollama pull" in text
    assert "estimate" in text.lower() or "estimates" in text.lower()
