import html
import os
import re
import smtplib
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from flask import Blueprint, jsonify, request, session
from services.pdf_service import render_checklist_pdf
from user.queries.user_queries import get_user_smtp_and_fullname

email_bp = Blueprint("email", __name__)


def _parse_emails(raw):
    if not raw:
        return []
    return [e.strip() for e in re.split(r"[\s,;]+", raw.strip()) if e.strip()]


def _get_smtp_config_for_domain(domain):
    try:
        from dbconnect import get_connection
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT SmtpServer, SmtpPort, SSL FROM dbo.EmailConfig WHERE LOWER(Domain) = LOWER(?)",
                (domain,),
            )
            row = cur.fetchone()
            if row:
                return row[0], int(row[1]), bool(int(row[2]))
    except Exception:
        pass
    return None


def _send_via_smtp(sender_email, sender_pw, to_list, cc_list, subject, body_text, pdf_bytes):
    domain = sender_email.split("@")[-1].lower()
    cfg = _get_smtp_config_for_domain(domain)
    if cfg:
        smtp_host, smtp_port, use_ssl = cfg
    else:
        smtp_host = os.environ.get("SMTP_HOST") or (
            "smtp.office365.com"
            if any(k in domain for k in ("punetechtrol", "outlook", "hotmail", "office365"))
            else "smtp.gmail.com"
        )
        smtp_port = int(os.environ.get("SMTP_PORT", 587))
        use_ssl = False

    msg = MIMEMultipart("mixed")
    msg["From"] = sender_email
    msg["To"] = ", ".join(to_list)
    if cc_list:
        msg["Cc"] = ", ".join(cc_list)
    msg["Subject"] = subject

    if body_text:
        html_body = html.escape(body_text).replace("\n", "<br>")
        msg.attach(MIMEText(f'<div style="font-family:Arial,sans-serif;font-size:14px;line-height:1.5;">{html_body}</div>', "html"))

    if pdf_bytes:
        pdf_part = MIMEApplication(pdf_bytes, _subtype="pdf")
        pdf_part.add_header("Content-Disposition", "attachment", filename="checklist.pdf")
        msg.attach(pdf_part)

    all_recipients = to_list + cc_list
    if cfg:
        try:
            with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
                if use_ssl:
                    server.ehlo()
                    server.starttls()
                    server.ehlo()
                server.login(sender_email, sender_pw)
                server.sendmail(sender_email, all_recipients, msg.as_string())
        except smtplib.SMTPServerDisconnected:
            with smtplib.SMTP_SSL(smtp_host, 465, timeout=15) as server:
                server.login(sender_email, sender_pw)
                server.sendmail(sender_email, all_recipients, msg.as_string())
        return
    try:
        with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(sender_email, sender_pw)
            server.sendmail(sender_email, all_recipients, msg.as_string())
    except smtplib.SMTPServerDisconnected:
        with smtplib.SMTP_SSL(smtp_host, 465, timeout=15) as server:
            server.login(sender_email, sender_pw)
            server.sendmail(sender_email, all_recipients, msg.as_string())


@email_bp.route("/api/send-email", methods=["POST"])
def api_send_email():
    try:
        data = request.get_json(force=True) or {}
        to_list = _parse_emails(data.get("to") or "")
        cc_list = _parse_emails(data.get("cc") or "")
        subject = (data.get("subject") or "CHECK LIST COVER NOTE").strip()
        body_text = data.get("body") or ""
        checklist = data.get("checklist") or {}

        if not to_list:
            return jsonify({"error": "At least one receiver email is required"}), 400

        username = session.get("user")
        row = get_user_smtp_and_fullname(username)
        sender_email = row[0] if row else None
        sender_pw = row[1] if row else None
        sender_fullname = row[2] if row else None

        if sender_fullname:
            checklist["prepared_by"] = sender_fullname

        pdf_bytes = render_checklist_pdf(checklist)
        if pdf_bytes is None:
            return jsonify({"error": "Failed to generate PDF"}), 500

        if sender_email and sender_pw:
            try:
                _send_via_smtp(sender_email, sender_pw, to_list, cc_list, subject, body_text, pdf_bytes)
                return jsonify({"message": f"Email sent to {', '.join(to_list)}"})
            except Exception:
                pass

        fallback = get_user_smtp_and_fullname("kabir")
        if not fallback or not fallback[0] or not fallback[1]:
            return jsonify({"error": "Email failed and fallback account (kabir) is not configured."}), 500

        _send_via_smtp(fallback[0], fallback[1], to_list, cc_list, subject, body_text, pdf_bytes)
        return jsonify({"message": f"Email sent via fallback ({fallback[0]}) to {', '.join(to_list)}"})
    except Exception as e:
        return jsonify({"error": f"Email Error: {str(e)}"}), 500


@email_bp.route("/api/test-email", methods=["POST"])
def api_test_email():
    debug_info = {}
    try:
        data = request.get_json(silent=True) or {}
        sender_email = (data.get("email") or "").strip()
        sender_pw = data.get("email_password") or ""
        if not sender_email or not sender_pw:
            username = session.get("user")
            row = get_user_smtp_and_fullname(username)
            if not row or not row[0] or not row[1]:
                return jsonify({"error": "Please enter/save SMTP Email ID and Password first."}), 400
            sender_email, sender_pw = row[0], row[1]

        domain = sender_email.split("@")[-1].lower()
        cfg = _get_smtp_config_for_domain(domain)
        if cfg:
            smtp_host, smtp_port, use_ssl = cfg
        else:
            smtp_host = os.environ.get("SMTP_HOST") or (
                "smtp.office365.com"
                if any(k in domain for k in ("punetechtrol", "outlook", "hotmail", "office365"))
                else "smtp.gmail.com"
            )
            smtp_port = int(os.environ.get("SMTP_PORT", 587))
            use_ssl = False

        debug_info = {
            "server": smtp_host,
            "port": smtp_port,
            "ssl": use_ssl,
            "to": sender_email,
            "cc": "-",
            "body": "PTPL-ERP TEST EMAIL",
        }
        _send_via_smtp(sender_email, sender_pw, [sender_email], [], "PTPL-ERP TEST EMAIL", "PTPL-ERP TEST EMAIL", None)
        return jsonify({"message": f"Test email sent to {sender_email}", "debug": debug_info})
    except Exception as e:
        return jsonify({"error": f"SMTP Error: {str(e)}", "debug": debug_info}), 500
