from prompt_engine.prompt_templates import TASK_INSTRUCTIONS


def enrich_prompt_with_task_spec(prompt_text: str, task: str, mode: str = "zero-shot") -> str:
    spec = TASK_INSTRUCTIONS.get(task, "Execute the requested NLP task accurately.")
    return f"{prompt_text}\n[Task Constraint ({mode}): {spec}]"
