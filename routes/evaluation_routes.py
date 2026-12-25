import json
from flask import Blueprint, render_template, send_file
from mpe_project_utils.security import admin_required
from services.visualization_service import get_dashboard_analytics
from services.report_service import export_experiment_results_csv
from database.db import get_connection

evaluation_bp = Blueprint("evaluation", __name__, url_prefix="/admin")


@evaluation_bp.route("/results")
@admin_required
def results():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """SELECT r.*, e.experiment_name, e.model_name, e.task, d.filename
           FROM experiment_results r
           JOIN experiments e ON r.experiment_id = e.experiment_id
           LEFT JOIN datasets d ON e.dataset_id = d.dataset_id
           ORDER BY r.result_id DESC"""
    )
    rows = []
    for r in cur.fetchall():
        item = dict(r)
        item["cm_parsed"] = json.loads(item["confusion_matrix_json"]) if item.get("confusion_matrix_json") else {"labels": [], "matrix": []}
        rows.append(item)
    conn.close()
    return render_template("admin/results.html", results=rows)


@evaluation_bp.route("/graphs")
@admin_required
def graphs():
    analytics = get_dashboard_analytics()
    return render_template("admin/graphs.html", analytics=analytics)


@evaluation_bp.route("/language-analysis")
@admin_required
def language_analysis():
    analytics = get_dashboard_analytics()
    return render_template("admin/language_analysis.html", analytics=analytics)


@evaluation_bp.route("/reports", methods=["GET", "POST"])
@admin_required
def reports():
    analytics = get_dashboard_analytics()
    return render_template("admin/reports.html", analytics=analytics)


@evaluation_bp.route("/reports/export-csv")
@admin_required
def export_csv():
    path = export_experiment_results_csv()
    return send_file(path, as_attachment=True)
