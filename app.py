import os
from flask import Flask, jsonify, redirect, request, send_from_directory, session, url_for
from admin.routes import admin_bp
from services.email_service import email_bp
from user.functionalities.auth_routes import auth_bp
from user.functionalities.checklist_routes import checklist_bp
from user.functionalities.profile_routes import profile_bp

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__, static_folder=BASE_DIR, static_url_path="")
app = Flask(__name__, static_folder=os.path.join(BASE_DIR, "frontend", "css"), static_url_path="")
app.secret_key = os.environ.get("SECRET_KEY", "ptpl-secret-key-2026")


@app.before_request
def require_login():
    # --- DEV TEST BYPASS (uncomment next 2 lines to bypass login) ---
    # session.setdefault("user", "admin")
    # return None
    #----------------------------------------------------------
    open_paths = {"/login", "/api/login", "/api/fingerprint-login", "/api/captcha", "/logout", "/api/db-status", "/api/login-count"}
    if request.path in open_paths or request.path.endswith((".css", ".js", ".png", ".jpg", ".svg", ".ico")):
        return None
    if "user" not in session:
        if request.path.startswith("/api/"):
            return jsonify({"error": "Unauthorized"}), 401
        return redirect(url_for("auth.login_page"))
    allowed_setup_paths = {"/profile", "/api/me", "/api/update-smtp", "/api/change-password", "/logout"}
    if (session.get("must_change_password") or session.get("must_set_smtp")) and request.path not in allowed_setup_paths:
        if request.path.startswith("/api/"):
            return jsonify({"error": "Please complete your password and email setup in Profile first."}), 403
        param = "change_password=1" if session.get("must_change_password") else "setup_smtp=1"
        return redirect(f"/profile?{param}")
    return None


@app.route("/components/<path:filename>")
def serve_component(filename):
    return send_from_directory(os.path.join(BASE_DIR, "frontend", "components"), filename)


@app.route("/api/db-status", methods=["GET"])
def db_status():
    try:
        from dbconnect import get_connection
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
        return jsonify({"ok": True}), 200
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 503


@app.route("/api/login-count", methods=["GET"])
def login_count():
    try:
        from dbconnect import get_connection
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT stat_value FROM dbo.AppStats WHERE stat_key = 'total_logins'")
            row = cur.fetchone()
            return jsonify({"count": int(row[0]) if row else 0})
    except Exception:
        return jsonify({"count": 0})


app.register_blueprint(auth_bp)
app.register_blueprint(profile_bp)
app.register_blueprint(checklist_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(email_bp)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
