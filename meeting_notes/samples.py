SAMPLES = {
    "Pricing check-in": '''Alex: "Maybe we should redesign the website."
Priya: "I'll check the pricing page by Friday."
Alex: "Let's decide about the redesign after that."''',
    "Launch planning": '''Jordan: "We need to finalize the launch date."
Sam: "Marketing assets are ready for Tuesday."
Taylor: "I will send the final schedule tomorrow."''',
    "Support rota": '''Casey: "Who is covering the night shift?"
Morgan: "I can take Thursday and Friday."
Riley: "Please let me know about weekends."'''
}

def get_sample(name):
    if name not in SAMPLES:
        raise KeyError(f"Unknown sample {name!r}. Available: {', '.join(SAMPLES)}")
    return SAMPLES[name]

def sample_names():
    return list(SAMPLES)
