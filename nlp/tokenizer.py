import re


def multilingual_tokenize(text: str) -> list[str]:
    if not text:
        return []
    return re.findall(r"\w+", text, flags=re.UNICODE)
