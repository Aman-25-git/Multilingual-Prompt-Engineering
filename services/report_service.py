import os
import csv
from config import Config
from database.db import get_connection
from mpe_project_utils.helpers import utc_now_str


def export_experiment_results_csv() -> str:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """SELECT r.result_id, e.experiment_name, e.model_name, e.task, r.strategy_code, r.language,
                  r.accuracy, r.precision, r.recall, r.f1_score, r.execution_time, r.sample_count, r.created_at
           FROM experiment_results r
           JOIN experiments e ON r.experiment_id = e.experiment_id
           ORDER BY r.result_id DESC"""
    )
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()

    os.makedirs(Config.REPORTS_FOLDER, exist_ok=True)
    filename = f"multilingual_prompt_report_{utc_now_str().replace(':', '-').replace(' ', '_')}.csv"
    out_path = os.path.join(Config.REPORTS_FOLDER, filename)

    headers = [
        "result_id", "experiment_name", "model_name", "task", "strategy_code", "language",
        "accuracy", "precision", "recall", "f1_score", "execution_time", "sample_count", "created_at"
    ]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    return out_path
