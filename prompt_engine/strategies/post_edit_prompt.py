class PostEditPromptStrategy:
    code = "post_edit_prompt"
    name = "Translation Post-Editing Prompt"

    def render(self, task: str, language: str, text: str, **kwargs) -> str:
        return (
            f"STAGE 1 (INITIAL DRAFT): Generate baseline {task} output for ({language}): {text}\n"
            f"STAGE 2 (MQM POST-EDITING): Check adequacy, fluency, and cultural preservation, then output refined result."
        )
