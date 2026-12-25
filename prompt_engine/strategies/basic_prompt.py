class EnBasicStrategy:
    code = "en_basic"
    name = "En-Basic (English Direct)"

    def render(self, task: str, language: str, text: str, **kwargs) -> str:
        return (
            f"TASK: {task.upper()}\n"
            f"INPUT LANGUAGE: {language.upper()}\n"
            f"TEXT: {text}\n"
            f"INSTRUCTION: Perform {task} accurately and return the concise result."
        )
