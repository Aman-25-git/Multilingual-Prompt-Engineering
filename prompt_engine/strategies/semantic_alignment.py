class SemanticAlignmentStrategy:
    code = "semantic_alignment"
    name = "Semantic Alignment (X-InSTA)"

    def render(self, task: str, language: str, text: str, examples: list[dict] = None, **kwargs) -> str:
        aligned = []
        for idx, ex in enumerate(examples or [], start=1):
            lbl = ex.get("label") or ex.get("target_text") or "positive"
            aligned.append(
                f"[Aligned Exemplar {idx} | Lang={ex.get('language', 'en')} -> Target={language}]\n"
                f"Source Text: {ex['text']}\nTask-Aligned Label: {lbl}"
            )
        block = "\n".join(aligned) if aligned else "Task-Aligner: Map source semantics directly to target label space."
        return (
            f"CROSS-LINGUAL IN-CONTEXT SOURCE-TARGET ALIGNMENT (X-InSTA)\n"
            f"TASK: {task}\n{block}\n\nTARGET QUERY ({language}): {text}\nALIGNED OUTPUT:"
        )
