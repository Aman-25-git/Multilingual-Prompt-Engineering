import json
from database.db import get_connection
from evaluation.language_wise_metrics import aggregate_language_metrics
from evaluation.prompt_ranking import rank_prompt_strategies
from services.training_service import get_training_metadata


def get_dashboard_analytics() -> dict:
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) AS c FROM users")
    total_users = cur.fetchone()["c"]

    cur.execute("SELECT COUNT(*) AS c FROM datasets")
    total_datasets = cur.fetchone()["c"]

    cur.execute("SELECT COUNT(*) AS c FROM experiments")
    total_experiments = cur.fetchone()["c"]

    cur.execute("SELECT COUNT(*) AS c FROM prompt_strategies WHERE is_active = 1")
    total_strategies = cur.fetchone()["c"]

    cur.execute("SELECT COUNT(*) AS c FROM predictions")
    total_predictions = cur.fetchone()["c"]

    cur.execute("SELECT * FROM experiment_results ORDER BY result_id DESC")
    results = [dict(r) for r in cur.fetchall()]

    cur.execute("SELECT language_scope FROM datasets ORDER BY dataset_id DESC LIMIT 1")
    latest_ds = cur.fetchone()
    supported_langs = latest_ds["language_scope"] if latest_ds else "en,hi,te,ta,bn,es,fr,ar"

    cur.execute(
        """SELECT prediction_id, task, language, prompt_strategy, predicted_label, created_at
           FROM predictions ORDER BY prediction_id DESC LIMIT 6"""
    )
    recent_predictions = [dict(r) for r in cur.fetchall()]

    conn.close()

    rankings = rank_prompt_strategies(results)
    lang_summary = aggregate_language_metrics(results)
    training_summary = get_training_metadata()

    best_strategy = rankings[0]["strategy_code"] if rankings else "N/A"
    highest_acc = round(max((r["accuracy"] for r in results), default=0.0) * 100, 2)

    latest_cm = {"labels": [], "matrix": []}
    for r in results:
        if r.get("confusion_matrix_json"):
            parsed_cm = json.loads(r["confusion_matrix_json"])
            if parsed_cm.get("labels"):
                latest_cm = parsed_cm
                break

    return {
        "kpis": {
            "total_users": total_users,
            "total_datasets": total_datasets,
            "total_experiments": total_experiments,
            "total_strategies": total_strategies,
            "total_predictions": total_predictions,
            "best_strategy": best_strategy,
            "highest_accuracy": highest_acc,
            "supported_languages": supported_langs,
        },
        "rankings": rankings,
        "language_summary": lang_summary,
        "latest_cm": latest_cm,
        "raw_results": results,
        "recent_predictions": recent_predictions,
        "training_summary": training_summary,
    }
