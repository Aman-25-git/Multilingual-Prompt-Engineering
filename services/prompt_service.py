from database.db import get_connection
from prompt_engine.prompt_builder import build_prompt
from prompt_engine.example_retriever import retrieve_few_shot_examples


def get_all_db_strategies(active_only: bool = False) -> list[dict]:
    conn = get_connection()
    cur = conn.cursor()
    if active_only:
        cur.execute("SELECT * FROM prompt_strategies WHERE is_active = 1 ORDER BY strategy_id ASC")
    else:
        cur.execute("SELECT * FROM prompt_strategies ORDER BY strategy_id ASC")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def construct_task_prompt(
    task: str,
    language: str,
    strategy_code: str,
    text: str,
    example_pool: list[dict] = None,
    num_examples: int = 2,
    mode: str = "zero-shot",
) -> str:
    use_examples = strategy_code in {"few_shot", "semantic_alignment"} or mode == "few-shot"
    examples = []
    if use_examples and example_pool:
        semantic = strategy_code == "semantic_alignment"
        examples = retrieve_few_shot_examples(
            query_text=text,
            pool_records=example_pool,
            k=num_examples,
            semantic=semantic,
            target_lang=language,
        )
    return build_prompt(
        task=task,
        language=language,
        strategy_code=strategy_code,
        text=text,
        examples=examples,
        mode=mode,
    )
