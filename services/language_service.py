from mpe_project_utils.constants import SUPPORTED_LANGUAGES
from nlp.language_detector import detect_language


def resolve_language(text: str, selected_lang: str = "auto") -> dict:
    code = detect_language(text) if (not selected_lang or selected_lang == "auto") else selected_lang.lower()
    info = SUPPORTED_LANGUAGES.get(
        code,
        {"name": code.upper(), "family": "Other / Multilingual", "resource": "Low-Resource"},
    )
    return {
        "code": code,
        "name": info["name"],
        "family": info["family"],
        "resource": info["resource"],
    }
