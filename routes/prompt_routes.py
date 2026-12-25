from flask import Blueprint, render_template, request, redirect, url_for, flash
from mpe_project_utils.security import admin_required
from database.db import get_connection

prompt_bp = Blueprint("prompt", __name__, url_prefix="/admin")


@prompt_bp.route("/prompt-methods", methods=["GET", "POST"])
@admin_required
def prompt_methods():
    conn = get_connection()
    cur = conn.cursor()
    if request.method == "POST":
        action = request.form.get("action")
        if action == "add":
            code = request.form.get("strategy_code", "").strip().lower().replace(" ", "_")
            name = request.form.get("strategy_name", "").strip()
            stype = request.form.get("strategy_type", "Custom").strip()
            tmpl = request.form.get("template", "").strip()
            desc = request.form.get("description", "").strip()
            if code and name and tmpl:
                cur.execute(
                    "INSERT OR REPLACE INTO prompt_strategies (strategy_code, strategy_name, strategy_type, template, description, is_active) VALUES (?, ?, ?, ?, ?, 1)",
                    (code, name, stype, tmpl, desc),
                )
                conn.commit()
                flash(f"Prompt strategy '{name}' saved.", "success")
        elif action == "toggle":
            sid = request.form.get("strategy_id", type=int)
            cur.execute("UPDATE prompt_strategies SET is_active = 1 - is_active WHERE strategy_id = ?", (sid,))
            conn.commit()
            flash("Strategy status updated.", "info")

    cur.execute("SELECT * FROM prompt_strategies ORDER BY strategy_id ASC")
    strategies = [dict(r) for r in cur.fetchall()]
    conn.close()
    return render_template("admin/prompt_methods.html", strategies=strategies)
