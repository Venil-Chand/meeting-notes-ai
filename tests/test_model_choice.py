from meeting_notes.model_choice import choose_model, PREFERRED_FAMILIES


def test_preferred_families_first_entry():
    assert PREFERRED_FAMILIES[0] == "gemma4"


def test_choose_model_prefers_gemma4_when_installed():
    installed = ["all-minilm:latest", "llama3.2:3b", "qwen2.5:7b", "gemma4:e4b"]
    assert choose_model(installed) == "gemma4:e4b"


def test_choose_model_respects_explicit_preferred():
    installed = ["all-minilm:latest", "llama3.2:3b", "qwen2.5:7b", "gemma4:e4b"]
    assert choose_model(installed, preferred="llama3.2:3b") == "llama3.2:3b"


def test_choose_model_falls_back_to_first_installed_when_preferred_not_found():
    installed = ["all-minilm:latest", "qwen2.5:7b"]
    assert choose_model(installed, preferred="gone:1b") == "qwen2.5:7b"


def test_choose_model_returns_first_installed_when_no_preferred_match():
    assert choose_model(["zzz:1b", "mistral:7b"]) == "mistral:7b"
    assert choose_model(["zzz:1b"]) == "zzz:1b"


def test_choose_model_returns_none_when_no_models_installed():
    assert choose_model([]) is None
