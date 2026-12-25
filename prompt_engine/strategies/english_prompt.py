class EnglishPromptStrategy:
    code = "english_prompt"
    name = "English Role-Structured Prompt"

    def render(self, task: str, language: str, text: str, **kwargs) -> str:
        return (
            f"SYSTEM ROLE: Senior Multilingual Computational Linguist.\n"
            f"TARGET TASK: {task}\n"
            f"SOURCE LANGUAGE CODE: {language}\n"
            f"INPUT TEXT: \"{text}\"\n"
            f"OUTPUT FORMAT: Return the primary label or target output clearly."
        )
