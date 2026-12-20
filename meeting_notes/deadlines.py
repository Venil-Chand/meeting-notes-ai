def normalize_deadline(text):
    if text is None or text.strip() == "":
        return "Not specified"
    if text.lower().startswith("by "):
        text = text[3:].strip()
    return text.strip()
