import os
from flask import Flask, jsonify, redirect, request, session, url_for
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
    open_paths = {"/login", "/api/login", "/api/captcha", "/logout"}
    if request.path in open_paths or request.path.endswith((".css", ".js", ".png", ".jpg", ".svg", ".ico")):
        return None
    if "user" not in session:
        if request.path.startswith("/api/"):
            return jsonify({"error": "Unauthorized"}), 401
        return redirect(url_for("auth.login_page"))
    return None


app.register_blueprint(auth_bp)
app.register_blueprint(profile_bp)
app.register_blueprint(checklist_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(email_bp)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
