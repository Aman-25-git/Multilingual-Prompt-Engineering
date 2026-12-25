NATIVE_HEADERS = {
    "te": "పని (Task): {task} | భాష: తెలుగు\nపాఠ్యం: {text}\nసూచన: పై తెలుగు వాక్యాన్ని విశ్లేషించి ఖచ్చితమైన ఫలితాన్ని ఇవ్వండి.",
    "hi": "कार्य (Task): {task} | भाषा: हिंदी\nपाठ: {text}\nनिर्देश: ऊपर दिए गए हिंदी वाक्य का विश्लेषण करें और सटीक परिणाम दें।",
    "ta": "பணி (Task): {task} | மொழி: தமிழ்\nஉரை: {text}\nவழிமுறை: மேற்கண்ட தமிழ் வாக்கியத்தை பகுப்பாய்வு செய்து சரியான முடிவை வழங்கவும்.",
    "es": "TAREA: {task} | IDIOMA: Español\nTEXTO: {text}\nINSTRUCCIÓN: Analice el texto y proporcione el resultado exacto.",
    "fr": "TÂCHE : {task} | LANGUE : Français\nTEXTE : {text}\nINSTRUCTION : Analysez le texte et fournissez le résultat exact.",
    "ar": "المهمة: {task} | اللغة: العربية\nالنص: {text}\nالتعليمات: حلل النص أعلاه وقدم النتيجة الدقيقة.",
    "en": "TASK: {task} | LANGUAGE: English\nTEXT: {text}\nINSTRUCTION: Analyze the text above and provide the exact output.",
}


class NativeBasicStrategy:
    code = "native_basic"
    name = "Native-Basic (Native Language)"

    def render(self, task: str, language: str, text: str, **kwargs) -> str:
        template = NATIVE_HEADERS.get(language.lower(), NATIVE_HEADERS["en"])
        return template.format(task=task, text=text)
