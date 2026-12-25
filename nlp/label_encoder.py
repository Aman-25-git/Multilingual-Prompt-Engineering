def normalize_label(raw_label: str) -> str:
    if not raw_label:
        return "neutral"
    val = str(raw_label).strip().lower()
    mapping = {
        "pos": "positive",
        "positive": "positive",
        "neg": "negative",
        "negative": "negative",
        "neu": "neutral",
        "neutral": "neutral",
        "toxic": "toxic",
        "non-toxic": "non-toxic",
        "clean": "non-toxic",
    }
    return mapping.get(val, val)
