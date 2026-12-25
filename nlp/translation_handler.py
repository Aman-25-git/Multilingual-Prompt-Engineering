BILINGUAL_GLOSSARY = {
    # Telugu -> English
    "చాలా": "very",
    "బాగుంది": "good",
    "అద్భుతంగా": "wonderful",
    "సూపర్": "super",
    "చెడ్డది": "bad",
    "వృధా": "waste",
    "ఆలస్యమైంది": "delayed",
    "పాడైంది": "damaged",
    "పర్వాలేదు": "okay/average",
    "సాధారణంగా": "average",
    "సినిమా": "movie",
    # Hindi -> English
    "बहुत": "very",
    "अच्छा": "good",
    "शानदार": "excellent",
    "बेकार": "useless/bad",
    "निराश": "disappointed",
    "ठीक-ठाक": "average",
    "बुरा": "bad",
    "ठंडा": "cold",
    # Tamil -> English
    "அருமையாக": "wonderful",
    "சிறப்பு": "great",
    "மோசமாக": "bad",
    "வீண்": "waste",
    "சுமாராக": "average",
    # Spanish -> English
    "maravillosa": "wonderful",
    "brillantes": "brilliant",
    "terrible": "terrible",
    "fría": "cold",
    # French -> English
    "excellent": "excellent",
    "mauvaise": "bad",
    # Arabic -> English
    "ممتازة": "excellent",
    "سيئة": "bad",
}


def extract_dictionary_glosses(text: str) -> str:
    hits = []
    for src, tgt in BILINGUAL_GLOSSARY.items():
        if src in text.lower() or src in text:
            hits.append(f"{src} -> {tgt}")
    return ", ".join(hits) if hits else "No external dictionary lookup needed"


def translate_to_english_pivot(text: str, source_lang: str) -> str:
    if source_lang == "en":
        return text
    glosses = extract_dictionary_glosses(text)
    return f"[En-Pivot from {source_lang} | Key Glosses: {glosses}] {text}"
