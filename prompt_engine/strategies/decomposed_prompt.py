class DecomposedPromptStrategy:
    code = "decomposed_prompt"
    name = "Decomposed Prompting (DecoMT / Sub-tasks)"

    def render(self, task: str, language: str, text: str, **kwargs) -> str:
        return (
            f"DECOMPOSED MULTILINGUAL PIPELINE ({task} - {language})\n"
            f"Sub-Problem 1: Segment '{text}' into atomic semantic phrases.\n"
            f"Sub-Problem 2: Evaluate each phrase independently.\n"
            f"Sub-Problem 3: Compose final unified {task} output."
        )
