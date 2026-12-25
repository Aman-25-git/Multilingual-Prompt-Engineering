from prompt_engine.prompt_registry import get_strategy
from prompt_engine.prompt_optimizer import enrich_prompt_with_task_spec
from prompt_engine.prompt_validator import validate_prompt


def build_prompt(
    task: str,
    language: str,
    strategy_code: str,
    text: str,
    examples: list[dict] = None,
    mode: str = "zero-shot",
) -> str:
    strategy = get_strategy(strategy_code)
    rendered = strategy.render(task=task, language=language, text=text, examples=examples)
    enriched = enrich_prompt_with_task_spec(rendered, task=task, mode=mode)
    ok, msg = validate_prompt(enriched)
    if not ok:
        raise ValueError(msg)
    return enriched
