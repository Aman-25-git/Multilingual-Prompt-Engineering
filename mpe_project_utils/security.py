from functools import wraps
import hashlib
import secrets
try:
    from werkzeug.security import generate_password_hash, check_password_hash
except ImportError:
    def generate_password_hash(password: str) -> str:
        salt = secrets.token_hex(16)
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000).hex()
        return f"pbkdf2:sha256:100000${salt}${dk}"

    def check_password_hash(pwd_hash: str, password: str) -> bool:
        try:
            _, salt, dk = pwd_hash.split("$")
            cand = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000).hex()
            return secrets.compare_digest(cand, dk)
        except Exception:
            return False

try:
    from flask import session, redirect, url_for, flash, jsonify, request
except ImportError:
    session = {}
    redirect = url_for = flash = jsonify = request = None


def hash_pwd(password: str) -> str:
    return generate_password_hash(password)


def check_pwd(password: str, pwd_hash: str) -> bool:
    return check_password_hash(pwd_hash, password)


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get("role") != "admin" or not session.get("user_id"):
            if request and request.path.startswith("/api/"):
                return jsonify({"error": "Admin authorization required"}), 403
            flash("Please log in with an Administrator account.", "warning")
            return redirect(url_for("auth.admin_login"))
        return f(*args, **kwargs)
    return decorated


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("user_id"):
            if request and request.path.startswith("/api/"):
                return jsonify({"error": "Authentication required"}), 401
            flash("Please log in to continue.", "warning")
            return redirect(url_for("auth.user_login"))
        return f(*args, **kwargs)
    return decorated
