from nlp.translation_handler import extract_dictionary_glosses


class DictionaryPromptStrategy:
    code = "dictionary_prompt"
    name = "Dictionary-Based Prompting (CoD / DIPMT)"

    def render(self, task: str, language: str, text: str, **kwargs) -> str:
        glosses = extract_dictionary_glosses(text)
        return (
            f"CHAIN-OF-DICTIONARY LEXICAL GUIDANCE\n"
            f"TASK: {task} | LANGUAGE: {language}\n"
            f"DICTIONARY MAPPINGS: {glosses}\n"
            f"INPUT TEXT: {text}\n"
            f"INSTRUCTION: Use the bilingual lexical entries above to produce an accurate output."
        )
