from nlp.translation_handler import translate_to_english_pivot


class TranslateEnStrategy:
    code = "translate_en"
    name = "Translate-En Prompting"

    def render(self, task: str, language: str, text: str, **kwargs) -> str:
        pivot = translate_to_english_pivot(text, language)
        return (
            f"STEP 1 (TRANSLATE-EN): {pivot}\n"
            f"STEP 2 (SOLVE IN ENGLISH): Execute {task} on the English semantic representation above."
        )
