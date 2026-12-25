import re

SCRIPT_RANGES = [
    ("te", re.compile(r"[\u0C00-\u0C7F]")),  # Telugu
    ("hi", re.compile(r"[\u0900-\u097F]")),  # Devanagari (Hindi)
    ("ta", re.compile(r"[\u0B80-\u0BFF]")),  # Tamil
    ("bn", re.compile(r"[\u0980-\u09FF]")),  # Bengali
    ("ar", re.compile(r"[\u0600-\u06FF]")),  # Arabic
]


def detect_language(text: str) -> str:
    if not text or not text.strip():
        return "en"
    for code, pattern in SCRIPT_RANGES:
        if pattern.search(text):
            return code

    lower = text.lower()
    if any(w in lower for w in [" el ", " la ", " los ", " las ", " muy ", " película ", " servicio ", " es "]):
        return "es"
    if any(w in lower for w in [" le ", " la ", " les ", " très ", " produit ", " mauvais ", " est "]):
        return "fr"

    try:
        from langdetect import detect
        code = detect(text)
        return code[:2] if code else "en"
    except Exception:
        return "en"
