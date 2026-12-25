import unicodedata
import re


def clean_multilingual_text(text: str) -> str:
    """
    Normalizes Unicode (NFC) while strictly preserving diacritics, Telugu/Devanagari/Tamil/Arabic
    matras and script characters, removing only control characters and redundant whitespace.
    """
    if not isinstance(text, str):
        return ""
    normalized = unicodedata.normalize("NFC", text)
    # Remove non-printable control characters except standard space
    cleaned = "".join(ch for ch in normalized if unicodedata.category(ch)[0] != "C" or ch in {"\n", "\t", " "})
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned
