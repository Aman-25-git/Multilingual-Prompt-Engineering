import time
from services.language_service import resolve_language
from services.prompt_service import construct_task_prompt
from services.llm_service import MultilingualLLMClient
from services.response_parser import parse_llm_response


def compare_prompts_on_text(
    text: str,
    task: str,
    language: str,
    strategy_codes: list[str],
    model_name: str,
    example_pool: list[dict] = None,
) -> list[dict]:
    lang_info = resolve_language(text, language)
    lang_code = lang_info["code"]
    llm = MultilingualLLMClient(model_name=model_name)

    comparisons = []
    for code in strategy_codes:
        t0 = time.perf_counter()
        prompt_str = construct_task_prompt(
            task=task,
            language=lang_code,
            strategy_code=code,
            text=text,
            example_pool=example_pool,
            num_examples=2,
            mode="few-shot" if code in {"few_shot", "semantic_alignment"} else "zero-shot",
        )
        res = llm.generate(prompt_str, text, task, lang_code, code)
        parsed = parse_llm_response(res["output_text"], task, res.get("predicted_label"))
        elapsed = round(time.perf_counter() - t0, 4)
        comparisons.append({
            "strategy_code": code,
            "detected_language": lang_code,
            "language_name": lang_info["name"],
            "prompt_rendered": prompt_str,
            "output_text": res["output_text"],
            "predicted_label": parsed,
            "confidence": res.get("confidence"),
            "execution_time": elapsed,
        })
    return comparisons
