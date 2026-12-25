from flask import Blueprint, render_template, request, redirect, url_for, flash
from mpe_project_utils.security import admin_required
from mpe_project_utils.constants import SUPPORTED_TASKS, AVAILABLE_MODELS, SUPPORTED_LANGUAGES
from services.dataset_service import get_all_datasets
from services.prompt_service import get_all_db_strategies
from services.experiment_service import create_experiment, run_multilingual_experiment
from services.training_service import train_and_evaluate_dataset, get_training_metadata
from database.db import get_connection

experiment_bp = Blueprint("experiment", __name__, url_prefix="/admin")


@experiment_bp.route("/experiments", methods=["GET", "POST"])
@admin_required
def experiments():
    datasets = get_all_datasets()
    strategies = get_all_db_strategies(active_only=True)
    if request.method == "POST":
        exp_name = request.form.get("experiment_name", "Multilingual Prompt Benchmark").strip()
        dataset_id = request.form.get("dataset_id", type=int)
        task = request.form.get("task", "Sentiment Analysis")
        model_name = request.form.get("model_name", AVAILABLE_MODELS[0])
        selected_langs = request.form.getlist("languages")
        lang_str = ",".join(selected_langs) if selected_langs else "all"
        prompt_mode = request.form.get("prompt_mode", "zero-shot")
        num_examples = request.form.get("num_examples", type=int) or 2
        temperature = request.form.get("temperature", type=float) or 0.2
        max_tokens = request.form.get("max_tokens", type=int) or 128
        split_ratio = request.form.get("split_ratio", type=float) or 0.3
        selected_strats = request.form.getlist("strategies")

        if not dataset_id:
            flash("Select a dataset before creating an experiment.", "danger")
        else:
            exp_id = create_experiment(
                exp_name, dataset_id, model_name, task, lang_str, prompt_mode, num_examples, temperature, max_tokens, split_ratio
            )
            if request.form.get("run_now") == "1":
                res = run_multilingual_experiment(exp_id, selected_strats or None)
                flash(f"Experiment '{exp_name}' executed ({res['evaluations_completed']} evaluations saved).", "success")
                return redirect(url_for("evaluation.results"))
            flash(f"Experiment '{exp_name}' (#{exp_id}) configured.", "success")

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """SELECT e.*, d.filename FROM experiments e
           LEFT JOIN datasets d ON e.dataset_id = d.dataset_id
           ORDER BY e.experiment_id DESC"""
    )
    exp_list = [dict(r) for r in cur.fetchall()]
    conn.close()
    return render_template(
        "admin/experiments.html",
        datasets=datasets,
        strategies=strategies,
        tasks=SUPPORTED_TASKS,
        models=AVAILABLE_MODELS,
        languages=SUPPORTED_LANGUAGES,
        experiments=exp_list,
    )


@experiment_bp.route("/train", methods=["GET", "POST"])
@admin_required
def train_dataset():
    datasets = get_all_datasets()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM experiments ORDER BY experiment_id DESC")
    exp_list = [dict(r) for r in cur.fetchall()]
    conn.close()

    training_summary = get_training_metadata()

    if request.method == "POST":
        action = request.form.get("action", "run_experiment")
        if action == "train_classifier":
            ds_id = request.form.get("dataset_id", type=int)
            if ds_id:
                try:
                    training_summary = train_and_evaluate_dataset(ds_id, save_artifacts=True)
                    flash(
                        f"Classifier trained on {training_summary['train_samples']} samples and tested on {training_summary['test_samples']} samples "
                        f"(Test Accuracy: {training_summary['test_accuracy']*100:.2f}%, F1: {training_summary['test_f1']*100:.2f}%).",
                        "success",
                    )
                except Exception as exc:
                    flash(str(exc), "danger")
        else:
            exp_id = request.form.get("experiment_id", type=int)
            if exp_id:
                try:
                    res = run_multilingual_experiment(exp_id)
                    flash(f"Experiment #{exp_id} finished ({res['evaluations_completed']} evaluations).", "success")
                    return redirect(url_for("evaluation.results"))
                except Exception as exc:
                    flash(str(exc), "danger")
    return render_template("admin/train_dataset.html", experiments=exp_list, datasets=datasets, training_summary=training_summary)


@experiment_bp.route("/test", methods=["GET", "POST"])
@admin_required
def test_dataset():
    datasets = get_all_datasets()
    strategies = get_all_db_strategies(active_only=True)
    test_output = None
    if request.method == "POST":
        text = request.form.get("test_text", "").strip()
        task = request.form.get("task", "Sentiment Analysis")
        lang = request.form.get("language", "auto")
        strat_codes = request.form.getlist("strategies") or ["en_basic", "native_basic", "cot_prompt", "semantic_alignment"]
        if text:
            from services.comparison_service import compare_prompts_on_text
            test_output = compare_prompts_on_text(text, task, lang, strat_codes, AVAILABLE_MODELS[0])
    return render_template("admin/test_dataset.html", datasets=datasets, strategies=strategies, tasks=SUPPORTED_TASKS, languages=SUPPORTED_LANGUAGES, test_output=test_output)
