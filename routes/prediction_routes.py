import time
import os
import pandas as pd
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from mpe_project_utils.security import login_required
from mpe_project_utils.constants import SUPPORTED_TASKS, SUPPORTED_LANGUAGES, AVAILABLE_MODELS
from services.prompt_service import get_all_db_strategies, construct_task_prompt
from services.language_service import resolve_language
from services.llm_service import MultilingualLLMClient
from services.response_parser import parse_llm_response
from services.comparison_service import compare_prompts_on_text
from services.visualization_service import get_dashboard_analytics
from database.db import get_connection
from config import Config
from mpe_project_utils.helpers import utc_now_str

prediction_bp = Blueprint("user", __name__, url_prefix="/user")


def _get_sample_pool() -> list[dict]:
    benchmark_file = os.path.join(Config.DATASETS_DIR, "samples", "multilingual_sentiment_benchmark.csv")
    if os.path.exists(benchmark_file):
        return pd.read_csv(benchmark_file).to_dict(orient="records")
    sample_file = os.path.join(Config.DATASETS_DIR, "samples", "multilingual_sentiment_sample.csv")
    if os.path.exists(sample_file):
        return pd.read_csv(sample_file).to_dict(orient="records")
    return []


@prediction_bp.route("/dashboard")
@login_required
def dashboard():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM predictions WHERE user_id = ? ORDER BY prediction_id DESC LIMIT 10", (session["user_id"],))
    recent = [dict(r) for r in cur.fetchall()]
    cur.execute("SELECT COUNT(*) AS c FROM predictions WHERE user_id = ?", (session["user_id"],))
    my_count = cur.fetchone()["c"]
    conn.close()
    analytics = get_dashboard_analytics()
    return render_template("user/dashboard.html", recent_predictions=recent, my_count=my_count, analytics=analytics)


@prediction_bp.route("/predict", methods=["GET", "POST"])
@login_required
def predict():
    strategies = get_all_db_strategies(active_only=True)
    result = None
    comparisons = None

    if request.method == "POST":
        text = request.form.get("input_text", "").strip()
        task = request.form.get("task", "Sentiment Analysis")
        lang = request.form.get("language", "auto")
        strategy_code = request.form.get("prompt_strategy", "en_basic")
        model_name = request.form.get("model_name", AVAILABLE_MODELS[0])
        compare_all = request.form.get("compare_multiple") == "1"

        if not text:
            flash("Please enter multilingual text to analyze.", "danger")
        else:
            pool = _get_sample_pool()
            if compare_all:
                codes = ["en_basic", "native_basic", "translate_en", "few_shot", "cot_prompt", "semantic_alignment"]
                comparisons = compare_prompts_on_text(text, task, lang, codes, model_name, example_pool=pool)
                result = comparisons[0]
            else:
                t0 = time.perf_counter()
                lang_info = resolve_language(text, lang)
                prompt_str = construct_task_prompt(
                    task=task,
                    language=lang_info["code"],
                    strategy_code=strategy_code,
                    text=text,
                    example_pool=pool,
                    num_examples=2,
                    mode="few-shot" if strategy_code in {"few_shot", "semantic_alignment"} else "zero-shot",
                )
                llm = MultilingualLLMClient(model_name=model_name)
                llm_res = llm.generate(prompt_str, text, task, lang_info["code"], strategy_code)
                parsed = parse_llm_response(llm_res["output_text"], task, llm_res.get("predicted_label"))
                elapsed = round(time.perf_counter() - t0, 4)

                conn = get_connection()
                cur = conn.cursor()
                cur.execute(
                    """INSERT INTO predictions
                       (user_id, input_text, language, task, prompt_strategy, model_name, prompt_rendered,
                        output_text, predicted_label, confidence, execution_time, created_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        session["user_id"], text, lang_info["code"], task, strategy_code, model_name,
                        prompt_str, llm_res["output_text"], parsed, llm_res.get("confidence"), elapsed, utc_now_str(),
                    ),
                )
                pred_id = cur.lastrowid
                cur.execute(
                    "INSERT INTO user_history (user_id, activity, route, timestamp) VALUES (?, ?, ?, ?)",
                    (session["user_id"], f"Ran {task} ({strategy_code}) -> {parsed}", "/user/predict", utc_now_str()),
                )
                conn.commit()
                conn.close()

                result = {
                    "prediction_id": pred_id,
                    "input_text": text,
                    "detected_language": lang_info["code"],
                    "language_name": lang_info["name"],
                    "task": task,
                    "strategy_code": strategy_code,
                    "model_name": model_name,
                    "prompt_rendered": prompt_str,
                    "output_text": llm_res["output_text"],
                    "predicted_label": parsed,
                    "confidence": llm_res.get("confidence"),
                    "execution_time": elapsed,
                }

    return render_template(
        "user/predict.html",
        tasks=SUPPORTED_TASKS,
        languages=SUPPORTED_LANGUAGES,
        strategies=strategies,
        models=AVAILABLE_MODELS,
        result=result,
        comparisons=comparisons,
    )


@prediction_bp.route("/prompt-selection")
@login_required
def prompt_selection():
    strategies = get_all_db_strategies(active_only=True)
    return render_template("user/prompt_selection.html", strategies=strategies)


@prediction_bp.route("/results")
@login_required
def results():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM predictions WHERE user_id = ? ORDER BY prediction_id DESC LIMIT 1", (session["user_id"],))
    row = cur.fetchone()
    conn.close()
    return render_template("user/results.html", prediction=dict(row) if row else None)


@prediction_bp.route("/compare-prompts", methods=["GET", "POST"])
@login_required
def compare_prompts():
    strategies = get_all_db_strategies(active_only=True)
    comparisons = None
    input_text = ""
    task = "Sentiment Analysis"
    language = "auto"
    if request.method == "POST":
        input_text = request.form.get("input_text", "").strip()
        task = request.form.get("task", "Sentiment Analysis")
        language = request.form.get("language", "auto")
        selected = request.form.getlist("strategies") or ["en_basic", "native_basic", "translate_en", "cot_prompt", "semantic_alignment"]
        if input_text:
            comparisons = compare_prompts_on_text(input_text, task, language, selected, AVAILABLE_MODELS[0], example_pool=_get_sample_pool())
    return render_template(
        "user/compare_prompts.html",
        strategies=strategies,
        tasks=SUPPORTED_TASKS,
        languages=SUPPORTED_LANGUAGES,
        comparisons=comparisons,
        input_text=input_text,
        selected_task=task,
        selected_lang=language,
    )


@prediction_bp.route("/performance")
@login_required
def performance():
    analytics = get_dashboard_analytics()
    return render_template("user/performance.html", analytics=analytics)


@prediction_bp.route("/graphs")
@login_required
def graphs():
    analytics = get_dashboard_analytics()
    return render_template("user/graphs.html", analytics=analytics)


@prediction_bp.route("/profile")
@login_required
def profile():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT user_id, name, email, username, role, created_at FROM users WHERE user_id = ?", (session["user_id"],))
    user = cur.fetchone()
    conn.close()
    return render_template("user/profile.html", user=dict(user) if user else {})
