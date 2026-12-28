import os
import re

def test_docs_index_links_all_files():
    """Ensure every .md file in docs/ (except index.md) has a link."""
    text = open("docs/index.md", encoding="utf-8").read()
    links = re.findall(r"\]\(([^)]+\.md)\)", text)
    docs = {f for f in os.listdir("docs") if f.endswith(".md") and f != "index.md"}
    missing = docs - {os.path.basename(l) for l in links}
    assert not missing, f"missing files: {sorted(missing)}"

def test_docs_index_no_broken_links():
    """Ensure every linked file actually exists."""
    text = open("docs/index.md", encoding="utf-8").read()
    links = re.findall(r"\]\(([^)]+\.md)\)", text)
    for l in links:
        assert os.path.exists(os.path.join("docs", l)), f"broken link: {l}"

def test_docs_index_first_line():
    """Ensure the first line is exactly '# Documentation'."""
    text = open("docs/index.md", encoding="utf-8").read()
    assert text.splitlines()[0] == "# Documentation"

def test_docs_index_descriptions_not_short():
    """Ensure each description has at least 4 words after the link."""
    text = open("docs/index.md", encoding="utf-8").read()
    short = [l for l in text.splitlines() if l.startswith("- ") and len(l.split("): ")[-1].split()) < 4]
    assert not short, f"short descriptions: {short}"
