import re

POS_CUES = {
    # English
    "good", "great", "amazing", "excellent", "wonderful", "super", "fantastic", "love", "best", "outstanding",
    "impressive", "delicious", "thrilled", "fast", "clear", "brilliant", "fascinating", "clean", "helpful",
    "unforgettable", "breathtaking", "effortlessly", "remarkable", "accurate", "comfortable", "reliable", "smooth",
    "enjoyable", "vibrant", "crisp", "responsive", "recommend", "perfect", "worth", "satisfied", "delighted",
    # Telugu
    "బాగుంది", "అద్భుతంగా", "సూపర్", "మంచి", "రుచిగా", "సంతోషంగా", "ఆకట్టుకుంది", "శుభ్రంగా",
    "ఆనందాన్ని", "సులభంగా", "భద్రంగా", "స్పష్టంగా", "సౌకర్యంగా", "మెచ్చుకోదగినది", "అత్యుత్తమ", "నచ్చింది",
    "వేగంగా", "ప్రశాంతంగా", "మర్యాదగా", "సమర్థవంతంగా",
    # Hindi
    "अच्छा", "शानदार", "पसंद", "बेहतरीन", "लाजवाब", "स्वादिष्ट", "सराहनीय", "अद्भुत", "ताज़ा",
    "सुकून", "सुरक्षित", "प्रभावशाली", "आरामदायक", "उत्कृष्ट", "संतुष्ट", "तेज़", "रोचक", "सुंदर", "मज़ेदार", "प्रेरणादायक",
    # Tamil
    "அருமையாக", "சிறப்பு", "நல்ல", "சுவையாகவும்", "அபாரமாக", "தூய்மையாக", "பயனுள்ளதாகவும்",
    "தெளிவாக", "இதமாகவும்", "சிறப்பாக", "மகிழ்ச்சி", "விரைவாகவும்", "பாதுகாப்பான", "அற்புதம்", "திருப்தி",
    # Bengali
    "অসাধারণ", "দারুণ", "সুস্বাদু", "চমৎকার", "ভালো", "মজবুত", "অবিশ্বাস্য", "প্রশংসনীয়",
    "মনোরম", "পরিষ্কার", "আরামদায়ক", "নিখুঁত", "দ্রুত", "সন্তুষ্ট", "চোখজুড়ানো", "আনন্দদায়ক",
    # Spanish
    "maravillosa", "brillantes", "excelente", "bueno", "deliciosa", "impecable", "fascinante", "nítido",
    "increíblemente", "acogedor", "admirable", "rápido", "cómodo", "perfectamente", "satisfecho", "fantástico",
    # French
    "excellent", "génial", "parfait", "savoureux", "remarquable", "exceptionnelle", "passionnant",
    "chaleureux", "impressionnante", "silencieux", "fluide", "propres", "attentionné", "rapide", "soigné", "satisfait",
    # Arabic
    "ممتازة", "رائع", "جيد", "لذيذ", "مبهر", "نقية", "ملهم", "نظيفة",
    "متعاوناً", "متقن", "مريحة", "محكم", "سريع", "سلس", "مفيد", "الاحترافية", "ممتع",
}

NEG_CUES = {
    # English
    "bad", "terrible", "worst", "disappointed", "slow", "waste", "poor", "broken", "hate", "awful",
    "crashes", "horrible", "regret", "confusing", "missing", "rude", "cold", "drains", "overpriced",
    "delayed", "lacked", "tore", "noisy", "dirty", "predictable", "wooden", "jamming", "defective", "useless",
    "uncomfortable", "blurry", "fragile", "unresponsive", "scratched", "annoying", "unhelpful",
    # Telugu
    "చెడ్డది", "వృధా", "ఆలస్యమైంది", "పాడైంది", "చెత్త", "దారుణమైన", "నిరాశ", "బోరింగ్", "బాగాలేదు", "పనికిరాని",
    "నెమ్మదిగా", "బలహీనంగా", "ఆగిపోతోంది", "తక్కువగా", "రాలేదు", "ఆపేసింది", "లేవు", "విరిగిపోయింది", "చల్లగా", "చికాకు",
    # Hindi
    "बेकार", "निराश", "बुरा", "ठंडा", "घटिया", "बर्बादी", "खराब", "कमजोर", "उबाऊ", "बेस्वाद",
    "गलत", "जटिल", "शोर", "व्यर्थ", "खामियाँ", "फटा", "गंदा", "टूटा", "धीमी", "निराशाजनक",
    # Tamil
    "மோசமாக", "வீண்", "கெட்ட", "தாமதமானது", "ஏமாற்றம்", "சலிப்பாக", "பழுதாகிவிட்டது", "மட்டமான",
    "முடங்குகிறது", "குழப்பமாக", "கிழிந்துவிட்டது", "உடைந்த", "குளிர்ச்சியாகவும்", "சுவையற்றதாகவும்", "பயனற்ற", "காணவில்லை",
    # Bengali
    "বাজে", "নষ্ট", "অপচয়", "খারাপ", "হতাশাজনক", "দুর্বল", "একঘেয়ে", "ভাঙা", "বিস্বাদ",
    "দেরি", "ক্র্যাশ", "বিভ্রান্তিকর", "ঠান্ডা", "ময়লা", "বিরক্তিকর", "ক্ষতিগ্রস্ত", "অকেজো",
    # Spanish
    "terrible", "malo", "fría", "horrible", "pésima", "aburrida", "decepcionado", "deficiente", "confusas",
    "retrasó", "pérdida", "roto", "lenta", "predecible", "rayones", "defecto", "inútil", "sucio",
    # French
    "mauvaise", "nul", "déçu", "médiocre", "ennuyeux", "horrible", "déception", "cassée", "plante",
    "froids", "perte", "déchiré", "retard", "incompréhensible", "rayures", "lente", "bruyant", "sale",
    # Arabic
    "سيئة", "فاشل", "رديء", "بارداً", "مملة", "مزعجة", "إهدار", "خيبة", "يتعطل",
    "مكسوراً", "تأخر", "ضعيفاً", "خدوش", "ضوضاء", "بطيئة", "قبيح", "تالف",
}

NEU_CUES = {
    # English
    "average", "standard", "basic", "typical", "moderate", "ordinary", "normal", "acceptable", "adequate",
    "routine", "scheduled", "expected", "straightforward", "compact", "decent", "regular",
    # Telugu
    "సాధారణంగా", "పర్వాలేదు", "సరిపోతుంది", "మధ్యస్థ", "ప్రాథమిక", "వాస్తవికంగా", "సరిపోయింది", "మామూలుగా",
    # Hindi
    "सामान्य", "ठीक-ठाक", "साधारण", "बुनियादी", "उपयुक्त", "मध्यम", "निर्धारित", "औसत",
    # Tamil
    "சுமாராக", "சாதாரண", "வழக்கமான", "மிதமான", "போதுமானது", "அடிப்படை", "திட்டமிட்ட",
    # Bengali
    "মোটামুটি", "সাধারণ", "মাঝারি", "স্বাভাবিক", "প্রচলিত", "উপযুক্ত", "নির্ধারিত",
    # Spanish
    "estándar", "normal", "aceptable", "moderados", "sencilla", "adecuada", "programada", "habitual",
    # French
    "classique", "ordinaire", "corrects", "convenable", "modérée", "intermédiaires", "normalement", "habituelle",
    # Arabic
    "مقبولة", "تقليدي", "اعتيادي", "متوسطة", "عادي", "معتادة", "مباشر", "موضوعي",
}

NEGATION_CUES = {"not", "no", "never", "नहीं", "లేదు", "ఏమాత్రం", "இல்லை", "না", "pas", "aucun", "لا", "ليس"}


def extract_lexicon_signals(text: str) -> dict:
    lower = (text or "").lower()
    tokens = set(re.findall(r"\w+", lower, flags=re.UNICODE))

    pos_hits = len(tokens & POS_CUES) + sum(1 for c in POS_CUES if c in lower)
    neg_hits = len(tokens & NEG_CUES) + sum(1 for c in NEG_CUES if c in lower)
    neu_hits = len(tokens & NEU_CUES) + sum(1 for c in NEU_CUES if c in lower)
    negation_hits = len(tokens & NEGATION_CUES)

    # Flip positive cues when explicit negation is present without negative words
    effective_pos = pos_hits
    effective_neg = neg_hits
    if negation_hits > 0 and pos_hits > 0 and neg_hits == 0:
        effective_pos = max(0, pos_hits - 1)
        effective_neg += 1
    elif negation_hits > 0 and neg_hits > 0:
        effective_neg += 1

    return {
        "pos_hits": effective_pos,
        "neg_hits": effective_neg,
        "neu_hits": neu_hits,
        "negation_hits": negation_hits,
        "net_polarity": effective_pos - effective_neg,
        "has_exclamation": 1 if "!" in text else 0,
    }
