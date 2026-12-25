from flask import Blueprint, render_template, request, redirect, url_for, flash
from mpe_project_utils.security import admin_required
from services.visualization_service import get_dashboard_analytics
from services.llm_service import test_llm_connection, get_runtime_llm_settings
from database.db import get_connection
from mpe_project_utils.constants import AVAILABLE_MODELS

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/dashboard")
@admin_required
def dashboard():
    analytics = get_dashboard_analytics()
    return render_template("admin/dashboard.html", analytics=analytics)


@admin_bp.route("/users")
@admin_required
def view_users():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT user_id, name, email, username, role, created_at FROM users ORDER BY user_id DESC")
    users = [dict(r) for r in cur.fetchall()]
    conn.close()
    return render_template("admin/user_data.html", users=users)


@admin_bp.route("/user-history")
@admin_required
def user_history():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """SELECT h.*, u.name, u.email FROM user_history h
           LEFT JOIN users u ON h.user_id = u.user_id
           ORDER BY h.history_id DESC LIMIT 200"""
    )
    logs = [dict(r) for r in cur.fetchall()]
    conn.close()
    return render_template("admin/user_history.html", logs=logs)


@admin_bp.route("/user-predictions")
@admin_required
def user_predictions():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """SELECT p.*, u.name FROM predictions p
           LEFT JOIN users u ON p.user_id = u.user_id
           ORDER BY p.prediction_id DESC LIMIT 200"""
    )
    preds = [dict(r) for r in cur.fetchall()]
    conn.close()
    return render_template("admin/user_predictions.html", predictions=preds)


@admin_bp.route("/model-settings", methods=["GET", "POST"])
@admin_required
def model_settings():
    conn = get_connection()
    cur = conn.cursor()
    test_result = None
    if request.method == "POST":
        action = request.form.get("action", "save")
        if action == "save":
            for key in ["llm_provider", "llm_model", "llm_api_base", "default_temperature", "default_max_tokens"]:
                val = request.form.get(key, "").strip()
                if val:
                    cur.execute("INSERT OR REPLACE INTO system_settings (setting_key, setting_value) VALUES (?, ?)", (key, val))
            api_key = request.form.get("llm_api_key")
            if api_key is not None:
                cur.execute("INSERT OR REPLACE INTO system_settings (setting_key, setting_value) VALUES (?, ?)", ("llm_api_key", api_key.strip()))
            conn.commit()
            flash("LLM Provider, API Connection & Hyperparameter settings saved.", "success")
        elif action == "test":
            test_result = test_llm_connection()
            flash(f"LLM Connection active via '{test_result['provider_used']}' ({test_result['latency_ms']} ms).", "info")
    conn.close()
    settings = get_runtime_llm_settings()
    return render_template("admin/model_settings.html", settings=settings, models=AVAILABLE_MODELS, test_result=test_result)
