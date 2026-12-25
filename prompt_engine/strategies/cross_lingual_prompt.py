class CrossLingualStrategy:
    code = "cross_lingual"
    name = "Cross-Lingual Prompting (XLT / CLP)"

    def render(self, task: str, language: str, text: str, **kwargs) -> str:
        return (
            f"I want you to act as an expert {task} reasoner for {language}.\n"
            f"Request: {text}\n"
            f"1. Understand the semantic intent in {language} and align it with English cross-lingual concepts.\n"
            f"2. Solve {task} step-by-step and output the final standardized answer."
        )
