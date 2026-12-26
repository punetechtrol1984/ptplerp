import os
from flask import Blueprint, Response, jsonify, request, send_from_directory, session
from admin.queries.admin_queries import is_user_admin
from services.pdf_service import render_checklist_pdf
from user.queries.checklist_queries import (
    INDUSTRY_TYPES,
    clean_payload,
    delete_checklist_by_id,
    fetch_checklist_by_id,
    fetch_recent_user_checklists,
    fetch_selection_options,
    fetch_user_checklists,
    get_checklist_rev_info,
    insert_checklist,
    update_checklist_by_id,
)
from user.queries.user_queries import get_user_fullname

checklist_bp = Blueprint("checklist", __name__)
FRONTEND_USER_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "frontend", "user")


@checklist_bp.route("/checklist")
@checklist_bp.route("/checklist_Entry")
def checklist():
    return send_from_directory(FRONTEND_USER_DIR, "pochecklist.html")


@checklist_bp.route("/checklist-list")
@checklist_bp.route("/checklist_List")
def checklist_list():
    return send_from_directory(FRONTEND_USER_DIR, "pochecklist_list.html")


@checklist_bp.route("/api/industry-types", methods=["GET"])
def get_industry_types():
    return jsonify(fetch_selection_options()["industries"])


@checklist_bp.route("/api/selection-options", methods=["GET"])
def get_selection_options():
    return jsonify(fetch_selection_options())


@checklist_bp.route("/api/checklists", methods=["GET"])
def list_checklists():
    user = session.get("user")
    return jsonify(fetch_user_checklists(user, is_admin=is_user_admin(user)))


@checklist_bp.route("/api/checklists/recent", methods=["GET"])
def list_recent_checklists():
    user = session.get("user")
    from_date = (request.args.get("from") or "").strip()
    to_date = (request.args.get("to") or "").strip()
    page = request.args.get("page", type=int)
    per_page = request.args.get("per_page", type=int)
    filter_user = (request.args.get("user") or "").strip()
    is_admin = session.get("administrator")
    if is_admin is None:
        is_admin = is_user_admin(user)
    return jsonify(fetch_recent_user_checklists(user, from_date, to_date, is_admin=bool(is_admin), page=page, per_page=per_page, filter_user=filter_user))


@checklist_bp.route("/api/checklists/<int:checklist_id>", methods=["GET"])
def get_checklist(checklist_id):
    user = session.get("user")
    row = fetch_checklist_by_id(checklist_id, user, is_admin=is_user_admin(user))
    if not row:
        return jsonify({"error": "Checklist not found"}), 404
    fullname = get_user_fullname(row.get("prepared_by") or user)
    if fullname:
        row["prepared_by"] = fullname
    return jsonify(row)


@checklist_bp.route("/api/checklists/preview-pdf", methods=["POST"])
def preview_checklist_pdf():
    data = request.get_json(force=True) or {}
    username = session.get("user")
    if not data.get("prepared_by"):
        data["prepared_by"] = session.get("fullname") or username

    pdf_bytes = render_checklist_pdf(data)
    if pdf_bytes is None:
        return jsonify({"error": "Failed to generate PDF"}), 500

    resp = Response(pdf_bytes, mimetype="application/pdf")
    resp.headers["Content-Disposition"] = 'inline; filename="checklist.pdf"'
    return resp


@checklist_bp.route("/api/checklists/<int:checklist_id>/pdf", methods=["GET"])
def get_checklist_pdf(checklist_id):
    username = session.get("user")
    data = fetch_checklist_by_id(checklist_id, username, is_admin=is_user_admin(username))
    if not data:
        return jsonify({"error": "Checklist not found"}), 404

    creator = data.get("prepared_by") or username
    fullname = get_user_fullname(creator)
    if fullname:
        data["prepared_by"] = fullname

    pdf_bytes = render_checklist_pdf(data)
    if pdf_bytes is None:
        return jsonify({"error": "Failed to generate PDF"}), 500

    resp = Response(pdf_bytes, mimetype="application/pdf")
    resp.headers["Content-Disposition"] = f'inline; filename="checklist_{checklist_id}.pdf"'
    return resp


@checklist_bp.route("/api/checklists", methods=["POST"])
def create_checklist():
    data = request.get_json(force=True) or {}
    cleaned = clean_payload(data)
    if not cleaned.get("CU_NAME") or not cleaned.get("po_no"):
        return jsonify({"error": "Customer Name and PO Number are required"}), 400
    cleaned["prepared_by"] = session.get("user")
    parent_id = data.get("parent_id")
    if parent_id:
        info = get_checklist_rev_info(parent_id)
        if not info:
            return jsonify({"error": "Original checklist not found"}), 404
        if not info["is_latest"]:
            return jsonify({"error": "Only the latest revision can be revised."}), 400
        cleaned["RevNo"] = info["rev_no"] + 1
        cleaned["DocNo"] = info["doc_no"]
        cleaned["LastRev"] = "Y"
    else:
        cleaned["RevNo"] = 0
        cleaned["DocNo"] = None
        cleaned["LastRev"] = "Y"
    new_id = insert_checklist(cleaned)
    return jsonify({"id": new_id, "rev_no": cleaned["RevNo"], "doc_no": cleaned["DocNo"], "message": "Checklist saved"}), 201


@checklist_bp.route("/api/checklists/<int:checklist_id>", methods=["PUT"])
def update_checklist(checklist_id):
    username = session.get("user")
    data = request.get_json(force=True) or {}
    cleaned = clean_payload(data)
    cleaned["prepared_by"] = username
    if not update_checklist_by_id(checklist_id, username, cleaned):
        return jsonify({"error": "Checklist not found"}), 404
    return jsonify({"id": checklist_id, "message": "Checklist updated"})


@checklist_bp.route("/api/checklists/<int:checklist_id>", methods=["DELETE"])
def delete_checklist(checklist_id):
    if not delete_checklist_by_id(checklist_id, session.get("user")):
        return jsonify({"error": "Checklist not found"}), 404
    return jsonify({"message": "Checklist deleted"})
