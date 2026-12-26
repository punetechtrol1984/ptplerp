from dbconnect import get_connection


def get_user_for_login(username):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT username, password, fullname, administrator FROM dbo.USERS WHERE username = ?",
            (username,),
        )
        return cur.fetchone()


def get_user_smtp_and_fullname(username):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT email, email_password, fullname, administrator FROM dbo.USERS WHERE username = ?",
            (username,),
        )
        return cur.fetchone()


def get_user_fullname(username):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT fullname FROM dbo.USERS WHERE username = ?", (username,))
        row = cur.fetchone()
        return row[0] if row and row[0] else None


def update_user_smtp(username, email, email_password):
    with get_connection() as conn:
        cur = conn.cursor()
        if email_password:
            cur.execute(
                "UPDATE dbo.USERS SET email = ?, email_password = ? WHERE username = ?",
                (email, email_password, username),
            )
        else:
            cur.execute(
                "UPDATE dbo.USERS SET email = ? WHERE username = ?",
                (email, username),
            )
        conn.commit()


def get_user_password_hash(username):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT password FROM dbo.USERS WHERE username = ?", (username,))
        row = cur.fetchone()
        return row[0] if row else None


def update_user_password(username, password_hash):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("UPDATE dbo.USERS SET password = ? WHERE username = ?", (password_hash, username))
        conn.commit()


def get_user_photo(username):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT photo FROM dbo.USERS WHERE username = ?", (username,))
        row = cur.fetchone()
        return bytes(row[0]) if row and row[0] is not None else None


def update_user_photo(username, photo_bytes):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("UPDATE dbo.USERS SET photo = ? WHERE username = ?", (photo_bytes, username))
        conn.commit()


def get_user_webauthn_id(username):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT WebAuthnCredId FROM dbo.USERS WHERE username = ?", (username,))
        row = cur.fetchone()
        return row[0] if row and row[0] else None


def update_user_webauthn_id(username, cred_id):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("UPDATE dbo.USERS SET WebAuthnCredId = ? WHERE username = ?", (cred_id, username))
        conn.commit()
