import os
import random
import string
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from flask import Blueprint, Response, jsonify, redirect, request, send_from_directory, session, url_for
from user.queries.user_queries import get_user_for_login

auth_bp = Blueprint("auth", __name__)
ph = PasswordHasher()
FRONTEND_USER_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "frontend", "user")


@auth_bp.route("/login")
def login_page():
    if "user" in session:
        return redirect(url_for("profile.home"))
    return send_from_directory(FRONTEND_USER_DIR, "login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login_page"))


@auth_bp.route("/api/captcha")
def get_captcha():
    code = "".join(random.choices(string.ascii_uppercase + string.digits, k=5))
    session["captcha"] = code
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="140" height="44" viewBox="0 0 140 44">
      <rect width="140" height="44" rx="6" fill="#fee2e2" stroke="#fca5a5" stroke-width="1.5"/>
      <line x1="10" y1="12" x2="130" y2="32" stroke="#f87171" stroke-width="1.5"/>
      <line x1="15" y1="34" x2="125" y2="10" stroke="#fca5a5" stroke-width="1.5"/>
      <text x="70" y="29" text-anchor="middle" font-family="monospace" font-size="22" font-weight="bold" letter-spacing="5" fill="#991b1b">{code}</text>
    </svg>'''
    return Response(svg, mimetype="image/svg+xml")


@auth_bp.route("/api/login", methods=["POST"])
def api_login():
    data = request.get_json(force=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    captcha = (data.get("captcha") or "").strip().upper()

    expected_captcha = session.get("captcha", "")
    session.pop("captcha", None)
    if not expected_captcha or captcha != expected_captcha:
        return jsonify({"error": "Invalid CAPTCHA"}), 400

    row = get_user_for_login(username)
    if not row:
        return jsonify({"error": "Invalid username or password"}), 401
    try:
        ph.verify(row[1], password)
    except VerifyMismatchError:
        return jsonify({"error": "Invalid username or password"}), 401

    session["user"] = row[0]
    session["fullname"] = row[2] or row[0]
    session["administrator"] = bool(row[3])
    try:
        from dbconnect import get_connection
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("UPDATE dbo.AppStats SET stat_value = stat_value + 1 WHERE stat_key = 'total_logins'")
            ip = (request.headers.get("X-Forwarded-For") or request.remote_addr or "").split(",")[0].strip()
            if ip.count(":") == 1:
                ip = ip.split(":")[0]
            loc = None
            isp = None
            if ip and ip not in ("127.0.0.1", "::1"):
                try:
                    import json, urllib.request
                    with urllib.request.urlopen(f"http://ip-api.com/json/{ip}?fields=city,country,isp", timeout=2) as resp:
                        geo = json.loads(resp.read().decode("utf-8"))
                        parts = [p for p in (geo.get("city"), geo.get("country")) if p]
                        if parts:
                            loc = ", ".join(parts)
                        isp = geo.get("isp") or None
                except Exception:
                    pass
            ua = request.headers.get("User-Agent") or ""
            browser = "Edge" if "Edg" in ua else ("Chrome" if "Chrome" in ua else ("Firefox" if "Firefox" in ua else ("Safari" if "Safari" in ua else "Other")))
            os_name = "Windows" if "Windows" in ua else ("Android" if "Android" in ua else ("iOS" if ("iPhone" in ua or "iPad" in ua) else ("macOS" if "Mac OS" in ua else ("Linux" if "Linux" in ua else "Other"))))
            dev_type = "Mobile" if any(k in ua for k in ("Mobile", "Android", "iPhone")) else ("Tablet" if "iPad" in ua else "Desktop")
            device_info = f"{browser} • {os_name} • {dev_type}"
            cur.execute(
                "UPDATE dbo.USERS SET LastLogon = DATEADD(minute, 330, GETUTCDATE()), LastLoginIP = ?, LastLoginLocation = ?, LastLoginDevice = ?, LastLoginISP = ? WHERE username = ?",
                (ip or None, loc, device_info, isp, row[0]),
            )
            conn.commit()
    except Exception:
        pass
    session["must_change_password"] = (password == "123456")
    from user.queries.user_queries import get_user_smtp_and_fullname
    smtp_row = get_user_smtp_and_fullname(row[0])
    session["must_set_smtp"] = not (smtp_row and smtp_row[0] and smtp_row[1])
    return jsonify({
        "message": "Login successful",
        "user": row[0],
        "default_password": session["must_change_password"],
        "must_set_smtp": session["must_set_smtp"],
    })


@auth_bp.route("/api/fingerprint-login", methods=["POST"])
def api_fingerprint_login():
    data = request.get_json(force=True) or {}
    username = (data.get("username") or "").strip()
    cred_id = (data.get("cred_id") or "").strip()
    if not username or not cred_id:
        return jsonify({"error": "Username and fingerprint credential are required"}), 400

    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT username, fullname, administrator, WebAuthnCredId FROM dbo.USERS WHERE username = ?",
            (username,),
        )
        row = cur.fetchone()
    if not row or not row[3] or row[3] != cred_id:
        return jsonify({"error": "Fingerprint not recognized for this user"}), 401

    session["user"] = row[0]
    session["fullname"] = row[1] or row[0]
    session["administrator"] = bool(row[2])
    session["must_change_password"] = False
    from user.queries.user_queries import get_user_smtp_and_fullname
    smtp_row = get_user_smtp_and_fullname(row[0])
    session["must_set_smtp"] = not (smtp_row and smtp_row[0] and smtp_row[1])
    try:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("UPDATE dbo.AppStats SET stat_value = stat_value + 1 WHERE stat_key = 'total_logins'")
            cur.execute("UPDATE dbo.USERS SET LastLogon = DATEADD(minute, 330, GETUTCDATE()) WHERE username = ?", (row[0],))
            conn.commit()
    except Exception:
        pass
    return jsonify({
        "message": "Login successful",
        "user": row[0],
        "must_set_smtp": session["must_set_smtp"],
    })
