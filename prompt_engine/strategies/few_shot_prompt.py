class FewShotStrategy:
    code = "few_shot"
    name = "Few-Shot In-Context Prompting"

    def render(self, task: str, language: str, text: str, examples: list[dict] = None, **kwargs) -> str:
        ex_blocks = []
        for i, ex in enumerate(examples or [], start=1):
            lbl = ex.get("label") or ex.get("target_text") or "positive"
            ex_blocks.append(f"EXAMPLE {i} ({ex.get('language', 'en')}):\nTEXT: {ex['text']}\nOUTPUT: {lbl}")
        if not ex_blocks:
            ex_blocks = [
                "EXAMPLE 1 (en):\nTEXT: This product is fantastic!\nOUTPUT: positive",
                "EXAMPLE 2 (en):\nTEXT: The service was terrible.\nOUTPUT: negative",
            ]
        joined = "\n\n".join(ex_blocks)
        return f"TASK: {task}\n\n{joined}\n\nNOW SOLVE ({language}):\nTEXT: {text}\nOUTPUT:"
