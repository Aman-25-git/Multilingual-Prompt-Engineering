import os
import time
import json
import pandas as pd
from config import Config
from database.db import get_connection
from services.prompt_service import construct_task_prompt, get_all_db_strategies
from services.llm_service import MultilingualLLMClient
from services.response_parser import parse_llm_response
from services.evaluation_service import evaluate_predictions_for_task
from services.training_service import train_from_records
from mpe_project_utils.helpers import utc_now_str
from mpe_project_utils.logging_config import get_logger

logger = get_logger("experiment_service")


def create_experiment(
    experiment_name: str,
    dataset_id: int,
    model_name: str,
    task: str,
    languages: str,
    prompt_mode: str = "zero-shot",
    num_examples: int = 2,
    temperature: float = 0.2,
    max_tokens: int = 128,
    split_ratio: float = 0.3,
) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO experiments
           (experiment_name, dataset_id, model_name, task, languages, prompt_mode, num_examples,
            temperature, max_tokens, split_ratio, status, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'configured', ?)""",
        (experiment_name, dataset_id, model_name, task, languages, prompt_mode, num_examples, temperature, max_tokens, split_ratio, utc_now_str()),
    )
    exp_id = cur.lastrowid
    conn.commit()
    conn.close()
    return exp_id


def run_multilingual_experiment(experiment_id: int, strategy_codes: list[str] = None) -> dict:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM experiments WHERE experiment_id = ?", (experiment_id,))
    exp = cur.fetchone()
    if not exp:
        conn.close()
        raise ValueError("Experiment not found.")

    cur.execute("SELECT * FROM datasets WHERE dataset_id = ?", (exp["dataset_id"],))
    ds = cur.fetchone()
    if not ds:
        conn.close()
        raise ValueError("Linked dataset not found.")

    data_path = ds["processed_path"] if ds["processed_path"] and os.path.exists(ds["processed_path"]) else ds["filepath"]
    df = pd.read_csv(data_path) if data_path.endswith(".csv") else pd.read_excel(data_path)

    text_col = "text" if "text" in df.columns else "source_text"
    target_col = "label" if "label" in df.columns else ("target_text" if "target_text" in df.columns else None)
    if not target_col:
        conn.close()
        raise ValueError("Dataset lacks a ground-truth 'label' or 'target_text' column for evaluation.")

    train_pool = df[df["split"] == "train"].to_dict(orient="records") if "split" in df.columns else df.to_dict(orient="records")
    eval_df = df[df["split"] == "test"].copy() if "split" in df.columns and len(df[df["split"] == "test"]) > 0 else df.copy()

    # Fit multilingual classifier on train_pool only (strict train/test isolation)
    if exp["task"] in {"Sentiment Analysis", "Text Classification"} and len(train_pool) >= 12:
        prod_db = os.path.abspath(os.path.join(os.path.dirname(Config.DATASETS_DIR), "instance", "multilingual_prompt.db"))
        is_prod = os.path.abspath(Config.DB_PATH) == prod_db
        if is_prod:
            train_from_records(train_pool, save_artifacts=True)

    requested_langs = [l.strip().lower() for l in exp["languages"].split(",") if l.strip()]
    if not requested_langs or "all" in requested_langs:
        requested_langs = sorted(eval_df["language"].dropna().astype(str).str.lower().unique().tolist())

    all_strats = get_all_db_strategies(active_only=True)
    if strategy_codes:
        strategies = [s for s in all_strats if s["strategy_code"] in strategy_codes]
    else:
        strategies = all_strats[:6]  # Run top 6 core survey strategies by default for fast interactive execution

    llm = MultilingualLLMClient(model_name=exp["model_name"], temperature=exp["temperature"], max_tokens=exp["max_tokens"])

    cur.execute("UPDATE experiments SET status = 'running' WHERE experiment_id = ?", (experiment_id,))
    conn.commit()

    saved_count = 0
    for lang in requested_langs:
        lang_df = eval_df[eval_df["language"].astype(str).str.lower() == lang]
        if lang_df.empty:
            continue

        for strat in strategies:
            t0 = time.perf_counter()
            y_true = []
            y_pred = []
            for _, row in lang_df.iterrows():
                sample_text = str(row[text_col])
                truth = str(row[target_col]).strip().lower()
                prompt_str = construct_task_prompt(
                    task=exp["task"],
                    language=lang,
                    strategy_code=strat["strategy_code"],
                    text=sample_text,
                    example_pool=train_pool,
                    num_examples=exp["num_examples"],
                    mode=exp["prompt_mode"],
                )
                llm_out = llm.generate(prompt_str, sample_text, exp["task"], lang, strat["strategy_code"])
                pred_val = parse_llm_response(llm_out["output_text"], exp["task"], llm_out.get("predicted_label"))
                y_true.append(truth)
                y_pred.append(pred_val)

            elapsed = round(time.perf_counter() - t0, 4)
            metrics = evaluate_predictions_for_task(exp["task"], y_true, y_pred)

            cur.execute(
                """INSERT INTO experiment_results
                   (experiment_id, strategy_id, strategy_code, language, accuracy, precision, recall, f1_score,
                    generation_score, confusion_matrix_json, classification_report_json, execution_time, sample_count, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    experiment_id,
                    strat["strategy_id"],
                    strat["strategy_code"],
                    lang,
                    metrics["accuracy"],
                    metrics["precision"],
                    metrics["recall"],
                    metrics["f1_score"],
                    metrics["f1_score"],
                    json.dumps({"labels": metrics["labels"], "matrix": metrics["confusion_matrix"]}),
                    json.dumps(metrics["report"]),
                    elapsed,
                    len(y_true),
                    utc_now_str(),
                ),
            )
            cur.execute(
                """INSERT INTO prompt_experiment_logs
                   (experiment_id, prompt_version, response_status, error_message, execution_time, created_at)
                   VALUES (?, ?, 'success', NULL, ?, ?)""",
                (experiment_id, f"{strat['strategy_code']}:{lang}", elapsed, utc_now_str()),
            )
            saved_count += 1

    cur.execute("UPDATE experiments SET status = 'completed' WHERE experiment_id = ?", (experiment_id,))
    conn.commit()
    conn.close()
    logger.info(f"Completed experiment {experiment_id} with {saved_count} language-strategy evaluations.")
    return {"experiment_id": experiment_id, "evaluations_completed": saved_count}
