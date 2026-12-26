import os
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from flask import Blueprint, Response, jsonify, request, send_from_directory, session
from user.queries.user_queries import (
    get_user_password_hash,
    get_user_photo,
    get_user_smtp_and_fullname,
    get_user_webauthn_id,
    update_user_password,
    update_user_photo,
    update_user_smtp,
    update_user_webauthn_id,
)

profile_bp = Blueprint("profile", __name__)
ph = PasswordHasher()
FRONTEND_USER_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "frontend", "user")


@profile_bp.route("/")
def home():
    return send_from_directory(FRONTEND_USER_DIR, "home.html")


@profile_bp.route("/profile")
def profile_page():
    return send_from_directory(FRONTEND_USER_DIR, "profile.html")


@profile_bp.route("/api/me")
def api_me():
    username = session.get("user")
    fullname = session.get("fullname") or username
    is_admin = bool(session.get("administrator", False))

    if request.args.get("include_smtp") == "1":
        email = ""
        email_password = ""
        row = get_user_smtp_and_fullname(username)
        if row:
            email = row[0] or ""
            email_password = row[1] or ""
            fullname = row[2] or username
            is_admin = bool(row[3])
            session["fullname"] = fullname
            session["administrator"] = is_admin
        return jsonify({
            "username": username,
            "fullname": fullname,
            "email": email,
            "email_password": email_password,
            "administrator": is_admin,
            "has_fingerprint": bool(get_user_webauthn_id(username)),
        })

    return jsonify({
        "username": username,
        "fullname": fullname,
        "administrator": is_admin,
        "has_fingerprint": bool(get_user_webauthn_id(username)),
    })


@profile_bp.route("/api/update-smtp", methods=["POST"])
def api_update_smtp():
    data = request.get_json(force=True) or {}
    email = (data.get("email") or "").strip() or None
    email_password = data.get("email_password") or ""
    update_user_smtp(session.get("user"), email, email_password)
    if email and email_password:
        session["must_set_smtp"] = False
    return jsonify({"message": "SMTP email settings saved"})


@profile_bp.route("/api/change-password", methods=["POST"])
def api_change_password():
    data = request.get_json(force=True) or {}
    current_pw = data.get("current_password") or ""
    new_pw = data.get("new_password") or ""
    if not new_pw:
        return jsonify({"error": "New password cannot be empty"}), 400

    username = session.get("user")
    stored_hash = get_user_password_hash(username)
    if not stored_hash:
        return jsonify({"error": "User not found"}), 404
    try:
        ph.verify(stored_hash, current_pw)
    except VerifyMismatchError:
        return jsonify({"error": "Current password is incorrect"}), 400

    update_user_password(username, ph.hash(new_pw))
    session["must_change_password"] = False
    return jsonify({"message": "Password updated successfully"})


@profile_bp.route("/api/profile/photo", methods=["GET"])
def api_get_profile_photo():
    photo = get_user_photo(session.get("user"))
    if not photo:
        return "", 404
    return Response(photo, mimetype="image/png")


@profile_bp.route("/api/profile/photo", methods=["POST"])
def api_upload_profile_photo():
    file = request.files.get("photo")
    if not file or not file.filename:
        return jsonify({"error": "Please select an image file"}), 400
    data = file.read()
    if len(data) > 2 * 1024 * 1024:
        return jsonify({"error": "Image must be under 2 MB"}), 400
    update_user_photo(session.get("user"), data)
    return jsonify({"message": "Profile photo updated"})


@profile_bp.route("/api/profile/fingerprint", methods=["POST"])
def api_save_fingerprint():
    data = request.get_json(force=True) or {}
    cred_id = (data.get("cred_id") or "").strip()
    if not cred_id:
        return jsonify({"error": "Invalid credential"}), 400
    update_user_webauthn_id(session.get("user"), cred_id)
    return jsonify({"message": "Fingerprint login enabled"})
