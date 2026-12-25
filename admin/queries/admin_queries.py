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
        cur.execute("SELECT id, username, fullname, email, email_password, tk_no, administrator, LastLogon, LastLoginIP, LastLoginLocation, LastLoginDevice, LastLoginISP, created_at FROM dbo.USERS ORDER BY id")
        return [row_to_dict(cur, r) for r in cur.fetchall()]


def create_user(username, fullname, email, password_hash, administrator, tk_no=None, email_password=None):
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
            "INSERT INTO dbo.USERS (username, fullname, email, email_password, password, administrator, tk_no) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (username, fullname, email, email_password, password_hash, administrator, tk_no),
        )
        conn.commit()
    return True, f"User '{username}' created successfully"


def update_user(user_id, username, fullname, email, administrator, tk_no=None, email_password=None):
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
            "UPDATE dbo.USERS SET username = ?, fullname = ?, email = ?, email_password = ?, administrator = ?, tk_no = ? WHERE id = ?",
            (username, fullname, email, email_password, administrator, tk_no, user_id),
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


def list_email_configs(row_to_dict):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT EmailConfID, Domain, SmtpServer, SmtpPort, SSL FROM dbo.EmailConfig ORDER BY EmailConfID")
        return [row_to_dict(cur, r) for r in cur.fetchall()]


def create_email_config(domain, smtp_server, smtp_port, ssl):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT EmailConfID FROM dbo.EmailConfig WHERE LOWER(Domain) = LOWER(?)", (domain,))
        if cur.fetchone():
            return False, f"Domain '{domain}' already exists"
        cur.execute("SELECT ISNULL(MAX(EmailConfID), 0) + 1 FROM dbo.EmailConfig")
        next_id = int(cur.fetchone()[0])
        cur.execute(
            "INSERT INTO dbo.EmailConfig (EmailConfID, Domain, SmtpServer, SmtpPort, SSL) VALUES (?, ?, ?, ?, ?)",
            (next_id, domain, smtp_server, smtp_port, ssl),
        )
        conn.commit()
    return True, f"Email config for '{domain}' created successfully"


def update_email_config(conf_id, domain, smtp_server, smtp_port, ssl):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT EmailConfID FROM dbo.EmailConfig WHERE LOWER(Domain) = LOWER(?) AND EmailConfID <> ?",
            (domain, conf_id),
        )
        if cur.fetchone():
            return False, 400, f"Domain '{domain}' already exists"
        cur.execute(
            "UPDATE dbo.EmailConfig SET Domain = ?, SmtpServer = ?, SmtpPort = ?, SSL = ? WHERE EmailConfID = ?",
            (domain, smtp_server, smtp_port, ssl, conf_id),
        )
        if cur.rowcount == 0:
            return False, 404, "Email config not found"
        conn.commit()
    return True, 200, f"Email config for '{domain}' updated successfully"


def delete_email_config(conf_id):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM dbo.EmailConfig WHERE EmailConfID = ?", (conf_id,))
        if cur.rowcount == 0:
            return False, 404, "Email config not found"
        conn.commit()
    return True, 200, "Email config deleted successfully"


def list_selection_mst(row_to_dict):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT SelID, Industry, SalesUnit, SalesBranch, Equipment FROM dbo.SelectionMst ORDER BY SelID")
        return [row_to_dict(cur, r) for r in cur.fetchall()]


def create_selection_mst(industry, sales_unit, sales_branch, equipment):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO dbo.SelectionMst (Industry, SalesUnit, SalesBranch, Equipment) VALUES (?, ?, ?, ?)",
            (industry, sales_unit, sales_branch, equipment),
        )
        conn.commit()
    return True, "Selection Master entry added"


def update_selection_mst(sel_id, industry, sales_unit, sales_branch, equipment):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "UPDATE dbo.SelectionMst SET Industry = ?, SalesUnit = ?, SalesBranch = ?, Equipment = ? WHERE SelID = ?",
            (industry, sales_unit, sales_branch, equipment, sel_id),
        )
        if cur.rowcount == 0:
            return False, 404, "Entry not found"
        conn.commit()
    return True, 200, "Selection Master entry updated"


def delete_selection_mst(sel_id):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM dbo.SelectionMst WHERE SelID = ?", (sel_id,))
        if cur.rowcount == 0:
            return False, 404, "Entry not found"
        conn.commit()
    return True, 200, "Selection Master entry deleted"


def _get_selection_col_names(cur):
    cur.execute(
        "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS "
        "WHERE TABLE_NAME = 'SelectionMst' AND COLUMN_NAME <> 'SelID' ORDER BY ORDINAL_POSITION"
    )
    return [r[0] for r in cur.fetchall()]


def get_selection_columns():
    with get_connection() as conn:
        cur = conn.cursor()
        cols = _get_selection_col_names(cur)
        result = {}
        for col in cols:
            cur.execute(
                f"SELECT DISTINCT LTRIM(RTRIM([{col}])) FROM dbo.SelectionMst "
                f"WHERE [{col}] IS NOT NULL AND LTRIM(RTRIM([{col}])) <> '' ORDER BY 1"
            )
            result[col] = [r[0] for r in cur.fetchall()]
    return result


def add_selection_column_values(col, values):
    with get_connection() as conn:
        cur = conn.cursor()
        cols = _get_selection_col_names(cur)
        if col not in cols:
            return False, "Invalid column"
        added = 0
        for val in values:
            v = val.strip()
            if not v:
                continue
            cur.execute(f"SELECT 1 FROM dbo.SelectionMst WHERE LTRIM(RTRIM([{col}])) = ?", (v,))
            if not cur.fetchone():
                cur.execute(f"INSERT INTO dbo.SelectionMst ([{col}]) VALUES (?)", (v,))
                added += 1
        conn.commit()
    return True, f"Added {added} value(s) to {col}"


def delete_selection_column_value(col, value):
    with get_connection() as conn:
        cur = conn.cursor()
        cols = _get_selection_col_names(cur)
        if col not in cols:
            return False, "Invalid column"
        cur.execute(f"UPDATE dbo.SelectionMst SET [{col}] = NULL WHERE LTRIM(RTRIM([{col}])) = ?", (value,))
        null_checks = " AND ".join(f"[{c}] IS NULL" for c in cols)
        if null_checks:
            cur.execute(f"DELETE FROM dbo.SelectionMst WHERE {null_checks}")
        conn.commit()
    return True, f"Removed '{value}' from {col}"
