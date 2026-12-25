import time
from flask import Blueprint, jsonify, request, session
from mpe_project_utils.constants import SUPPORTED_LANGUAGES, SUPPORTED_TASKS, AVAILABLE_MODELS
from services.prompt_service import get_all_db_strategies, construct_task_prompt
from services.language_service import resolve_language
from services.llm_service import MultilingualLLMClient
from services.response_parser import parse_llm_response
from services.comparison_service import compare_prompts_on_text
from services.experiment_service import run_multilingual_experiment
from services.visualization_service import get_dashboard_analytics
from database.db import get_connection
from mpe_project_utils.helpers import utc_now_str

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.route("/languages", methods=["GET"])
def api_languages():
    return jsonify(SUPPORTED_LANGUAGES)


@api_bp.route("/tasks", methods=["GET"])
def api_tasks():
    return jsonify({"tasks": SUPPORTED_TASKS})


@api_bp.route("/prompt-strategies", methods=["GET"])
def api_prompt_strategies():
    return jsonify({"strategies": get_all_db_strategies(active_only=True)})


@api_bp.route("/predict", methods=["POST"])
def api_predict():
    data = request.get_json(silent=True) or {}
    text = str(data.get("text", "")).strip()
    if not text:
        return jsonify({"error": "text is required"}), 400
    task = data.get("task", "Sentiment Analysis")
    lang = data.get("language", "auto")
    strategy = data.get("prompt_strategy", "en_basic")
    model = data.get("model_name", AVAILABLE_MODELS[0])

    t0 = time.perf_counter()
    lang_info = resolve_language(text, lang)
    prompt_str = construct_task_prompt(task, lang_info["code"], strategy, text)
    llm = MultilingualLLMClient(model_name=model)
    res = llm.generate(prompt_str, text, task, lang_info["code"], strategy)
    parsed = parse_llm_response(res["output_text"], task, res.get("predicted_label"))
    elapsed = round(time.perf_counter() - t0, 4)

    if session.get("user_id"):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO predictions
               (user_id, input_text, language, task, prompt_strategy, model_name, prompt_rendered,
                output_text, predicted_label, confidence, execution_time, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (session["user_id"], text, lang_info["code"], task, strategy, model, prompt_str, res["output_text"], parsed, res.get("confidence"), elapsed, utc_now_str()),
        )
        conn.commit()
        conn.close()

    return jsonify({
        "detected_language": lang_info,
        "task": task,
        "prompt_strategy": strategy,
        "prompt_rendered": prompt_str,
        "output_text": res["output_text"],
        "predicted_label": parsed,
        "confidence": res.get("confidence"),
        "execution_time": elapsed,
    })


@api_bp.route("/compare-prompts", methods=["POST"])
def api_compare_prompts():
    data = request.get_json(silent=True) or {}
    text = str(data.get("text", "")).strip()
    if not text:
        return jsonify({"error": "text is required"}), 400
    task = data.get("task", "Sentiment Analysis")
    lang = data.get("language", "auto")
    strategies = data.get("strategies") or ["en_basic", "native_basic", "translate_en", "cot_prompt", "semantic_alignment"]
    model = data.get("model_name", AVAILABLE_MODELS[0])
    results = compare_prompts_on_text(text, task, lang, strategies, model)
    return jsonify({"comparisons": results})


@api_bp.route("/experiment/start", methods=["POST"])
def api_experiment_start():
    data = request.get_json(silent=True) or {}
    exp_id = data.get("experiment_id")
    if not exp_id:
        return jsonify({"error": "experiment_id is required"}), 400
    try:
        out = run_multilingual_experiment(int(exp_id), data.get("strategies"))
        return jsonify(out)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


@api_bp.route("/experiment/status/<int:experiment_id>", methods=["GET"])
def api_experiment_status(experiment_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT experiment_id, experiment_name, status FROM experiments WHERE experiment_id = ?", (experiment_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return jsonify({"error": "Not found"}), 404
    return jsonify(dict(row))


@api_bp.route("/results", methods=["GET"])
def api_results():
    analytics = get_dashboard_analytics()
    return jsonify(analytics)


@api_bp.route("/language-metrics", methods=["GET"])
def api_language_metrics():
    analytics = get_dashboard_analytics()
    return jsonify({"language_summary": analytics["language_summary"]})


@api_bp.route("/dashboard-stats", methods=["GET"])
def api_dashboard_stats():
    analytics = get_dashboard_analytics()
    return jsonify(analytics["kpis"])
