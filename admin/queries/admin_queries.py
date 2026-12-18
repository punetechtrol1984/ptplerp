from dbconnect import get_connection


def is_user_admin(username):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT administrator FROM dbo.USERS WHERE username = ?", (username,))
        row = cur.fetchone()
        return bool(row and row[0])


def list_all_users(row_to_dict):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id, username, fullname, email, tk_no, administrator, created_at FROM dbo.USERS ORDER BY id")
        return [row_to_dict(cur, r) for r in cur.fetchall()]


def create_user(username, fullname, email, password_hash, administrator, tk_no=None):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id FROM dbo.USERS WHERE username = ?", (username,))
        if cur.fetchone():
            return False, f"Username '{username}' already exists"
        if tk_no is not None:
            cur.execute("SELECT id FROM dbo.USERS WHERE tk_no = ?", (tk_no,))
            if cur.fetchone():
                return False, f"Ticket Number '{tk_no}' already exists"
        cur.execute(
            "INSERT INTO dbo.USERS (username, fullname, email, password, administrator, tk_no) VALUES (?, ?, ?, ?, ?, ?)",
            (username, fullname, email, password_hash, administrator, tk_no),
        )
        conn.commit()
    return True, f"User '{username}' created successfully"


def update_user(user_id, username, fullname, email, administrator, tk_no=None):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id FROM dbo.USERS WHERE username = ? AND id <> ?", (username, user_id))
        if cur.fetchone():
            return False, 400, f"Username '{username}' already exists"
        if tk_no is not None:
            cur.execute("SELECT id FROM dbo.USERS WHERE tk_no = ? AND id <> ?", (tk_no, user_id))
            if cur.fetchone():
                return False, 400, f"Ticket Number '{tk_no}' already exists"
        cur.execute(
            "UPDATE dbo.USERS SET username = ?, fullname = ?, email = ?, administrator = ?, tk_no = ? WHERE id = ?",
            (username, fullname, email, administrator, tk_no, user_id),
        )
        if cur.rowcount == 0:
            return False, 404, "User not found"
        conn.commit()
    return True, 200, f"User '{username}' updated successfully"


def reset_user_password(user_id, password_hash):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("UPDATE dbo.USERS SET password = ? WHERE id = ?", (password_hash, user_id))
        if cur.rowcount == 0:
            return False, "User not found"
        conn.commit()
    return True, "Password reset successfully"


def delete_user(user_id, current_username):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT username FROM dbo.USERS WHERE id = ?", (user_id,))
        row = cur.fetchone()
        if not row:
            return False, 404, "User not found"
        if row[0] == current_username:
            return False, 400, "Cannot delete your own logged-in account"
        cur.execute("DELETE FROM dbo.USERS WHERE id = ?", (user_id,))
        conn.commit()
    return True, 200, f"User '{row[0]}' deleted successfully"
