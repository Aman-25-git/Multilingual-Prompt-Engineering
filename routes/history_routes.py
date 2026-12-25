from flask import Blueprint, render_template, session
from mpe_project_utils.security import login_required
from database.db import get_connection

history_bp = Blueprint("history", __name__, url_prefix="/user")


@history_bp.route("/history")
@login_required
def history():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM predictions WHERE user_id = ? ORDER BY prediction_id DESC", (session["user_id"],))
    predictions = [dict(r) for r in cur.fetchall()]
    conn.close()
    return render_template("user/history.html", predictions=predictions)
