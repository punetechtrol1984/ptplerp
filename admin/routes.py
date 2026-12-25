import os
from argon2 import PasswordHasher
from flask import Blueprint, jsonify, redirect, request, send_from_directory, session, url_for
from admin.queries.admin_queries import (
    add_selection_column_values,
    create_email_config,
    create_selection_mst,
    create_user,
    delete_email_config,
    delete_selection_column_value,
    delete_selection_mst,
    delete_user,
    get_selection_columns,
    is_user_admin,
    list_all_users,
    list_email_configs,
    list_selection_mst,
    reset_user_password,
    update_email_config,
    update_selection_mst,
    update_user,
)
from user.queries.checklist_queries import row_to_dict

admin_bp = Blueprint("admin", __name__)
ph = PasswordHasher()
FRONTEND_ADMIN_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend", "admin")


@admin_bp.route("/user")
@admin_bp.route("/admin")
@admin_bp.route("/admin/users")
def admin_page():
    if not is_user_admin(session.get("user")):
        return redirect(url_for("profile.home"))
    return send_from_directory(FRONTEND_ADMIN_DIR, "users.html")


@admin_bp.route("/api/users", methods=["GET"])
def api_list_users():
    if not is_user_admin(session.get("user")):
        return jsonify({"error": "Admin access required"}), 403
    return jsonify(list_all_users(row_to_dict))


@admin_bp.route("/api/users", methods=["POST"])
def api_create_user():
    if not is_user_admin(session.get("user")):
        return jsonify({"error": "Admin access required"}), 403
    data = request.get_json(force=True) or {}
    username = (data.get("username") or "").strip()
    fullname = (data.get("fullname") or "").strip() or None
    email = (data.get("email") or "").strip() or None
    email_password = data.get("email_password") or None
    password = data.get("password") or ""
    administrator = 1 if data.get("administrator") else 0
    raw_tk = str(data.get("tk_no") if data.get("tk_no") is not None else "").strip()
    try:
        tk_no = int(raw_tk) if raw_tk else None
    except ValueError:
        return jsonify({"error": "Ticket Number must be a valid number"}), 400

    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400

    ok, msg = create_user(username, fullname, email, ph.hash(password), administrator, tk_no, email_password)
    return jsonify({"message" if ok else "error": msg}), 201 if ok else 400


@admin_bp.route("/api/users/<int:user_id>", methods=["PUT"])
def api_update_user(user_id):
    if not is_user_admin(session.get("user")):
        return jsonify({"error": "Admin access required"}), 403
    data = request.get_json(force=True) or {}
    username = (data.get("username") or "").strip()
    fullname = (data.get("fullname") or "").strip() or None
    email = (data.get("email") or "").strip() or None
    email_password = data.get("email_password") or None
    administrator = 1 if data.get("administrator") else 0
    raw_tk = str(data.get("tk_no") if data.get("tk_no") is not None else "").strip()
    try:
        tk_no = int(raw_tk) if raw_tk else None
    except ValueError:
        return jsonify({"error": "Ticket Number must be a valid number"}), 400

    if not username:
        return jsonify({"error": "Username is required"}), 400

    ok, code, msg = update_user(user_id, username, fullname, email, administrator, tk_no, email_password)
    return jsonify({"message" if ok else "error": msg}), code


@admin_bp.route("/api/users/<int:user_id>/reset-password", methods=["POST"])
def api_reset_user_password(user_id):
    if not is_user_admin(session.get("user")):
        return jsonify({"error": "Admin access required"}), 403
    data = request.get_json(force=True) or {}
    new_pw = data.get("password") or "123456"
    ok, msg = reset_user_password(user_id, ph.hash(new_pw))
    return jsonify({"message" if ok else "error": msg}), 200 if ok else 404


@admin_bp.route("/api/users/<int:user_id>", methods=["DELETE"])
def api_delete_user(user_id):
    if not is_user_admin(session.get("user")):
        return jsonify({"error": "Admin access required"}), 403
    ok, code, msg = delete_user(user_id, session.get("user"))
    return jsonify({"message" if ok else "error": msg}), code


@admin_bp.route("/email-config")
def email_config_page():
    if not is_user_admin(session.get("user")):
        return redirect(url_for("profile.home"))
    return send_from_directory(FRONTEND_ADMIN_DIR, "email_config.html")


@admin_bp.route("/api/email-configs", methods=["GET"])
def api_list_email_configs():
    if not is_user_admin(session.get("user")):
        return jsonify({"error": "Admin access required"}), 403
    return jsonify(list_email_configs(row_to_dict))


@admin_bp.route("/api/email-configs", methods=["POST"])
def api_create_email_config():
    if not is_user_admin(session.get("user")):
        return jsonify({"error": "Admin access required"}), 403
    data = request.get_json(force=True) or {}
    domain = (data.get("domain") or "").strip().lower()
    smtp_server = (data.get("smtp_server") or "").strip()
    try:
        smtp_port = int(data.get("smtp_port"))
    except (TypeError, ValueError):
        return jsonify({"error": "SMTP Port must be a valid number"}), 400
    ssl = 1 if data.get("ssl") else 0
    if not domain or not smtp_server:
        return jsonify({"error": "Domain and SMTP Server are required"}), 400
    ok, msg = create_email_config(domain, smtp_server, smtp_port, ssl)
    return jsonify({"message" if ok else "error": msg}), 201 if ok else 400


@admin_bp.route("/api/email-configs/<int:conf_id>", methods=["PUT"])
def api_update_email_config(conf_id):
    if not is_user_admin(session.get("user")):
        return jsonify({"error": "Admin access required"}), 403
    data = request.get_json(force=True) or {}
    domain = (data.get("domain") or "").strip().lower()
    smtp_server = (data.get("smtp_server") or "").strip()
    try:
        smtp_port = int(data.get("smtp_port"))
    except (TypeError, ValueError):
        return jsonify({"error": "SMTP Port must be a valid number"}), 400
    ssl = 1 if data.get("ssl") else 0
    if not domain or not smtp_server:
        return jsonify({"error": "Domain and SMTP Server are required"}), 400
    ok, code, msg = update_email_config(conf_id, domain, smtp_server, smtp_port, ssl)
    return jsonify({"message" if ok else "error": msg}), code


@admin_bp.route("/api/email-configs/<int:conf_id>", methods=["DELETE"])
def api_delete_email_config(conf_id):
    if not is_user_admin(session.get("user")):
        return jsonify({"error": "Admin access required"}), 403
    ok, code, msg = delete_email_config(conf_id)
    return jsonify({"message" if ok else "error": msg}), code


@admin_bp.route("/selection-master")
def selection_master_page():
    if not is_user_admin(session.get("user")):
        return redirect(url_for("profile.home"))
    return send_from_directory(FRONTEND_ADMIN_DIR, "selection_master.html")


@admin_bp.route("/api/selection-mst", methods=["GET"])
def api_list_selection_mst():
    if not is_user_admin(session.get("user")):
        return jsonify({"error": "Admin access required"}), 403
    return jsonify(list_selection_mst(row_to_dict))


@admin_bp.route("/api/selection-mst", methods=["POST"])
def api_create_selection_mst():
    if not is_user_admin(session.get("user")):
        return jsonify({"error": "Admin access required"}), 403
    data = request.get_json(force=True) or {}
    industry = (data.get("industry") or "").strip() or None
    sales_unit = (data.get("sales_unit") or "").strip() or None
    sales_branch = (data.get("sales_branch") or "").strip() or None
    equipment = (data.get("equipment") or "").strip() or None
    if not any((industry, sales_unit, sales_branch, equipment)):
        return jsonify({"error": "Enter at least one field"}), 400
    ok, msg = create_selection_mst(industry, sales_unit, sales_branch, equipment)
    return jsonify({"message" if ok else "error": msg}), 201 if ok else 400


@admin_bp.route("/api/selection-mst/<int:sel_id>", methods=["PUT"])
def api_update_selection_mst(sel_id):
    if not is_user_admin(session.get("user")):
        return jsonify({"error": "Admin access required"}), 403
    data = request.get_json(force=True) or {}
    industry = (data.get("industry") or "").strip() or None
    sales_unit = (data.get("sales_unit") or "").strip() or None
    sales_branch = (data.get("sales_branch") or "").strip() or None
    equipment = (data.get("equipment") or "").strip() or None
    if not any((industry, sales_unit, sales_branch, equipment)):
        return jsonify({"error": "Enter at least one field"}), 400
    ok, code, msg = update_selection_mst(sel_id, industry, sales_unit, sales_branch, equipment)
    return jsonify({"message" if ok else "error": msg}), code


@admin_bp.route("/api/selection-mst/<int:sel_id>", methods=["DELETE"])
def api_delete_selection_mst(sel_id):
    if not is_user_admin(session.get("user")):
        return jsonify({"error": "Admin access required"}), 403
    ok, code, msg = delete_selection_mst(sel_id)
    return jsonify({"message" if ok else "error": msg}), code


@admin_bp.route("/api/selection-mst/columns", methods=["GET"])
def api_get_selection_columns():
    if not is_user_admin(session.get("user")):
        return jsonify({"error": "Admin access required"}), 403
    return jsonify(get_selection_columns())


@admin_bp.route("/api/selection-mst/columns", methods=["POST"])
def api_add_selection_columns():
    if not is_user_admin(session.get("user")):
        return jsonify({"error": "Admin access required"}), 403
    data = request.get_json(force=True) or {}
    col = (data.get("column") or "").strip()
    values = data.get("values") or []
    if not values:
        return jsonify({"error": "Enter at least one value"}), 400
    ok, msg = add_selection_column_values(col, values)
    return jsonify({"message" if ok else "error": msg}), 200 if ok else 400


@admin_bp.route("/api/selection-mst/columns", methods=["DELETE"])
def api_delete_selection_column():
    if not is_user_admin(session.get("user")):
        return jsonify({"error": "Admin access required"}), 403
    data = request.get_json(force=True) or {}
    col = (data.get("column") or "").strip()
    val = (data.get("value") or "").strip()
    ok, msg = delete_selection_column_value(col, val)
    return jsonify({"message" if ok else "error": msg}), 200 if ok else 400
