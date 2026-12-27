

def test_choosing_a_model_doc_exists_and_has_table():
    text = open("docs/choosing-a-model.md", encoding="utf-8").read()
    assert "# Choosing a model" in text and text.count("|") >= 12


def test_choosing_a_model_doc_contains_required_terms():
    text = open("docs/choosing-a-model.md", encoding="utf-8").read()
    for needle in ("gemma4:e4b", "RAM", "licen", "CPU", "Ollama model"):
        assert needle in text, needle


def test_choosing_a_model_doc_table_rows():
    text = open("docs/choosing-a-model.md", encoding="utf-8").read()
    rows = [line for line in text.splitlines() if line.startswith("|")]
    for name, size in (("gemma4:e4b", "6.6 GB"), ("qwen3.5:9b", "6.6 GB"), ("qwen3.5:4b", "3.3 GB")):
        assert any(name in row and size in row for row in rows), f"the table needs a row for {name} with its download size {size}; it has {rows}"


def test_choosing_a_model_doc_has_other_required_content():
    text = open("docs/choosing-a-model.md", encoding="utf-8").read()
    assert "ollama pull" in text
    assert "about 9 GB" in text
    assert "about 7 GB" in text
    assert "about 6 GB" in text
    assert "Apache 2.0" in text
    assert "slower on a CPU" in text
    assert "several minutes on a CPU" in text
