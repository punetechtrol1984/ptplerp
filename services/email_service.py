import os
import smtplib
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from flask import Blueprint, jsonify, request, session
from services.pdf_service import render_checklist_pdf
from user.queries.user_queries import get_user_smtp_and_fullname

email_bp = Blueprint("email", __name__)


@email_bp.route("/api/send-email", methods=["POST"])
def api_send_email():
    data = request.get_json(force=True) or {}
    to_email = (data.get("to") or "").strip()
    subject = (data.get("subject") or "CHECK LIST COVER NOTE").strip()
    body_text = data.get("body") or ""
    checklist = data.get("checklist") or {}

    if not to_email:
        return jsonify({"error": "Receiver email is required"}), 400

    username = session.get("user")
    row = get_user_smtp_and_fullname(username)
    if not row or not row[0] or not row[1]:
        return jsonify({"error": "Please configure your SMTP Email ID and Password in User Info first."}), 400

    sender_email, sender_pw, sender_fullname = row[0], row[1], row[2]
    if sender_fullname:
        checklist["prepared_by"] = sender_fullname

    domain = sender_email.split("@")[-1].lower()
    smtp_host = os.environ.get("SMTP_HOST") or (
        "smtp.office365.com"
        if any(k in domain for k in ("punetechtrol", "outlook", "hotmail", "office365"))
        else "smtp.gmail.com"
    )
    smtp_port = int(os.environ.get("SMTP_PORT", 587))

    msg = MIMEMultipart("mixed")
    msg["From"] = sender_email
    msg["To"] = to_email
    msg["Subject"] = subject

    if body_text:
        msg.attach(MIMEText(body_text, "plain"))

    pdf_bytes = render_checklist_pdf(checklist)
    if pdf_bytes is None:
        return jsonify({"error": "Failed to generate PDF"}), 500

    pdf_part = MIMEApplication(pdf_bytes, _subtype="pdf")
    pdf_part.add_header("Content-Disposition", "attachment", filename="checklist.pdf")
    msg.attach(pdf_part)

    try:
        try:
            with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(sender_email, sender_pw)
                server.sendmail(sender_email, [to_email], msg.as_string())
        except smtplib.SMTPServerDisconnected:
            with smtplib.SMTP_SSL(smtp_host, 465, timeout=15) as server:
                server.login(sender_email, sender_pw)
                server.sendmail(sender_email, [to_email], msg.as_string())
        return jsonify({"message": f"Email sent to {to_email}"})
    except Exception as e:
        return jsonify({"error": f"SMTP Error: {str(e)}"}), 500
