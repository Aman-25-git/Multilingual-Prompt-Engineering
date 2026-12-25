from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database.db import get_connection
from mpe_project_utils.security import hash_pwd, check_pwd
from mpe_project_utils.helpers import utc_now_str

auth_bp = Blueprint("auth", __name__)


def _log_history(user_id: int, activity: str, route: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO user_history (user_id, activity, route, timestamp) VALUES (?, ?, ?, ?)",
        (user_id, activity, route, utc_now_str()),
    )
    conn.commit()
    conn.close()


@auth_bp.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email = ? AND role = 'admin'", (email,))
        user = cur.fetchone()
        conn.close()
        if user and check_pwd(password, user["password_hash"]):
            session["user_id"] = user["user_id"]
            session["name"] = user["name"]
            session["email"] = user["email"]
            session["role"] = "admin"
            _log_history(user["user_id"], "Admin Logged In", "/admin/login")
            flash("Welcome back, Administrator.", "success")
            return redirect(url_for("admin.dashboard"))
        flash("Invalid admin email or password.", "danger")
    return render_template("auth/admin_login.html")


@auth_bp.route("/admin/logout")
def admin_logout():
    uid = session.get("user_id")
    if uid:
        _log_history(uid, "Admin Logged Out", "/admin/logout")
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.index"))


@auth_bp.route("/user/register", methods=["GET", "POST"])
def user_register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not name or not email or not username or len(password) < 6:
            flash("All fields are required and password must be at least 6 characters.", "danger")
            return render_template("auth/user_register.html")

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                "INSERT INTO users (name, email, username, password_hash, role, created_at) VALUES (?, ?, ?, ?, 'user', ?)",
                (name, email, username, hash_pwd(password), utc_now_str()),
            )
            conn.commit()
            flash("Registration successful! Please log in.", "success")
            return redirect(url_for("auth.user_login"))
        except Exception:
            flash("Email or username already exists.", "danger")
        finally:
            conn.close()
    return render_template("auth/user_register.html")


@auth_bp.route("/user/login", methods=["GET", "POST"])
def user_login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email = ?", (email,))
        user = cur.fetchone()
        conn.close()
        if user and check_pwd(password, user["password_hash"]):
            session["user_id"] = user["user_id"]
            session["name"] = user["name"]
            session["email"] = user["email"]
            session["role"] = user["role"]
            _log_history(user["user_id"], "User Logged In", "/user/login")
            flash(f"Welcome, {user['name']}!", "success")
            return redirect(url_for("user.dashboard"))
        flash("Invalid credentials.", "danger")
    return render_template("auth/user_login.html")


@auth_bp.route("/user/logout")
def user_logout():
    uid = session.get("user_id")
    if uid:
        _log_history(uid, "User Logged Out", "/user/logout")
    session.clear()
    flash("Logged out successfully.", "info")
    return redirect(url_for("main.index"))
