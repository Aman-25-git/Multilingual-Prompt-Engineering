class ChainOfThoughtStrategy:
    code = "cot_prompt"
    name = "Chain-of-Thought (En-CoT / Native-CoT)"

    def render(self, task: str, language: str, text: str, **kwargs) -> str:
        return (
            f"TASK: {task} | LANGUAGE: {language}\n"
            f"TEXT: {text}\n"
            f"REASONING PROCEDURE:\n"
            f"Step 1: Identify key lexical and morphological indicators in {language}.\n"
            f"Step 2: Resolve negation, idioms, or cultural framing.\n"
            f"Step 3: Map semantic polarity/structure to the {task} output space.\n"
            f"FINAL ANSWER:"
        )
