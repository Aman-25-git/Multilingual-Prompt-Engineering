import re
from nlp.label_encoder import normalize_label


def parse_llm_response(raw_output: str, task: str, fallback_label: str = None) -> str:
    if fallback_label and task in {"Sentiment Analysis", "Text Classification", "Toxicity Detection"}:
        return normalize_label(fallback_label)

    text = (raw_output or "").strip()
    if task in {"Sentiment Analysis", "Text Classification"}:
        m = re.search(r"\b(positive|negative|neutral)\b", text, flags=re.IGNORECASE)
        if m:
            return normalize_label(m.group(1))
        return "neutral"

    if task == "Toxicity Detection":
        if re.search(r"\bnon[-\s]?toxic\b", text, flags=re.IGNORECASE):
            return "non-toxic"
        if re.search(r"\btoxic\b", text, flags=re.IGNORECASE):
            return "toxic"
        return "non-toxic"

    return text
