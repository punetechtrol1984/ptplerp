from datetime import date, datetime
from decimal import Decimal
from dbconnect import get_connection

INDUSTRY_TYPES = [
    "ATOMIC ENERGY & NUCLEAR POWER",
    "AUTOMOBILES & ANCILLARIES",
    "BOILER",
    "BREWERY & DISTILLERY",
    "BUILDING AUTOMATION",
    "CEMENT",
    "CHEMICAL",
    "DAIRY",
    "DISTRIBUTORS & DEALERS",
    "ENGINEERING",
    "FERTILIZER",
    "GAS & PETROCHEMICALS",
    "HYDRAULIC",
    "MARINE SHIPBUILDING AND DEFENCE",
    "METAL & STEEL",
    "MINING",
    "OIL",
    "PAPER & PULP",
    "PHARMA & DRUG",
    "STEAM AND POWER GENERATION",
    "SUGAR",
    "SYNTHETIC FIBER AND TEXTILE",
    "TELECOMMUNICATION",
    "WATER AND WASTE WATER TREATMENT",
    "AGRO AND FOOD",
]

DECIMAL_FIELDS = [
    "total_qty", "total_po_value", "discount", "discounted_price", "effective_discount"
]

DATE_FIELDS = ["po_date", "reference_date", "checklist_date"]

TEXT_FIELDS = [
    "CU_NAME", "po_no", "sales_unit", "our_ref_no", "distributed_involvement",
    "industry_type", "product_name", "remark", "payment_terms", "ld_applicable",
    "ld_details", "bank_guarantee", "c1_cpg", "format_enclosed", "advance_received",
    "price_basis", "freight", "freight_mode", "packing_charges", "packing_Type", "transit_insurance",
    "pre_despatch_intimation", "transportation", "name_of_transporter",
    "delivery_period", "warranty", "tax_igst", "tax_sgst", "tax_cgst",
    "gst_percent", "tax_sez", "tax_me", "po_tax_confirms", "gst_no_bill_to", "gst_no_ship_to",
    "bill_to_party", "ship_to_party", "oa_points", "special_instruction",
    "inspection", "inspection_charges", "tpi_charges", "inspection_agency_details",
    "doc_spada", "docs_before_manufacturing", "docs_prior_to_despatch",
    "doc_manuals_copies", "docs_from_factory", "prepared_by", "LastRev",
]

INT_FIELDS = ["RevNo", "DocNo"]
ALL_FIELDS = TEXT_FIELDS + DATE_FIELDS + DECIMAL_FIELDS + INT_FIELDS


def serialize_value(val):
    if isinstance(val, (date, datetime)):
        return val.isoformat()
    if isinstance(val, Decimal):
        return float(val)
    return val


def row_to_dict(cursor, row):
    columns = [col[0] for col in cursor.description]
    return {col: serialize_value(val) for col, val in zip(columns, row)}


def clean_payload(data):
    data = dict(data)
    if "customer" in data and not data.get("CU_NAME"):
        data["CU_NAME"] = data["customer"]
    cleaned = {}
    for field in TEXT_FIELDS:
        val = data.get(field)
        cleaned[field] = str(val).strip() if val not in (None, "") else None
    for field in DATE_FIELDS:
        val = data.get(field)
        cleaned[field] = val if val not in (None, "") else None
    for field in DECIMAL_FIELDS:
        val = data.get(field)
        if val in (None, ""):
            cleaned[field] = None
        else:
            try:
                cleaned[field] = float(val)
            except (ValueError, TypeError):
                cleaned[field] = None
    for field in INT_FIELDS:
        val = data.get(field)
        try:
            cleaned[field] = int(val) if val not in (None, "") else 0
        except (ValueError, TypeError):
            cleaned[field] = 0
    return cleaned


def fetch_selection_options():
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT DISTINCT LTRIM(RTRIM(Industry)) FROM dbo.SelectionMst "
            "WHERE Industry IS NOT NULL AND LTRIM(RTRIM(Industry)) <> '' ORDER BY 1"
        )
        industries = [r[0] for r in cur.fetchall()]
        cur.execute(
            "SELECT DISTINCT LTRIM(RTRIM(SalesUnit)) FROM dbo.SelectionMst "
            "WHERE SalesUnit IS NOT NULL AND LTRIM(RTRIM(SalesUnit)) <> '' ORDER BY 1"
        )
        sales_units = [r[0] for r in cur.fetchall()]
    return {"industries": industries, "sales_units": sales_units}


def fetch_user_checklists(username, is_admin=False):
    with get_connection() as conn:
        cur = conn.cursor()
        if is_admin:
            cur.execute("""
                SELECT id, CU_NAME AS customer, po_no, po_date, our_ref_no, total_po_value, prepared_by, created_at
                FROM dbo.POChecklist
                ORDER BY id DESC
            """)
        else:
            cur.execute("""
                SELECT id, CU_NAME AS customer, po_no, po_date, our_ref_no, total_po_value, prepared_by, created_at
                FROM dbo.POChecklist
                WHERE prepared_by = ?
                ORDER BY id DESC
            """, (username,))
        return [row_to_dict(cur, r) for r in cur.fetchall()]


def fetch_recent_user_checklists(username, from_date=None, to_date=None, is_admin=False, page=None, per_page=None, filter_user=None):
    with get_connection() as conn:
        cur = conn.cursor()
        if is_admin:
            where_user = "prepared_by = ? AND " if filter_user else ""
            params = [filter_user] if filter_user else []
        else:
            where_user = "prepared_by = ? AND "
            params = [username]
        if from_date and to_date:
            where_clause = f"{where_user}CAST(created_at AS DATE) BETWEEN CONVERT(DATE, ?, 105) AND CONVERT(DATE, ?, 105)"
            q_params = params + [from_date, to_date]
        else:
            where_clause = f"{where_user}created_at >= DATEADD(day, -5, DATEADD(minute, 330, GETUTCDATE()))"
            q_params = params

        if page is not None and per_page is not None:
            offset = (page - 1) * per_page
            cur.execute(f"""
                SELECT id, CU_NAME AS customer, po_no, po_date, our_ref_no, industry_type, total_po_value, prepared_by, LastRev, created_at,
                       COUNT(*) OVER() AS _total
                FROM dbo.POChecklist
                WHERE {where_clause}
                ORDER BY id DESC
                OFFSET ? ROWS FETCH NEXT ? ROWS ONLY
            """, q_params + [offset, per_page])
            fetched = cur.fetchall()
            total = fetched[0][-1] if fetched else 0
            rows = []
            for r in fetched:
                d = row_to_dict(cur, r)
                d.pop("_total", None)
                rows.append(d)
            return {"rows": rows, "total": total, "page": page, "per_page": per_page}

        cur.execute(f"""
            SELECT id, CU_NAME AS customer, po_no, po_date, our_ref_no, industry_type, total_po_value, prepared_by, created_at
            FROM dbo.POChecklist
            WHERE {where_clause}
            ORDER BY id DESC
        """, q_params)
        return [row_to_dict(cur, r) for r in cur.fetchall()]


def fetch_checklist_by_id(checklist_id, username, is_admin=False):
    with get_connection() as conn:
        cur = conn.cursor()
        if is_admin:
            cur.execute("SELECT * FROM dbo.POChecklist WHERE id = ?", (checklist_id,))
        else:
            cur.execute("SELECT * FROM dbo.POChecklist WHERE id = ? AND prepared_by = ?", (checklist_id, username))
        row = cur.fetchone()
        if not row:
            return None
        d = row_to_dict(cur, row)
        d["customer"] = d.get("CU_NAME")
        d["RevNo"] = d.get("RevNo") if d.get("RevNo") is not None else 0
        cur.execute(
            "SELECT MAX(ISNULL(RevNo, 0)) FROM dbo.POChecklist WHERE CU_NAME = ? AND po_no = ?",
            (d.get("CU_NAME"), d.get("po_no")),
        )
        max_rev_row = cur.fetchone()
        max_rev = max_rev_row[0] if max_rev_row and max_rev_row[0] is not None else 0
        d["is_latest_rev"] = (d["RevNo"] == max_rev)
        return d


def get_checklist_rev_info(checklist_id):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT CU_NAME, po_no, ISNULL(RevNo, 0), ISNULL(DocNo, id), LastRev FROM dbo.POChecklist WHERE id = ?", (checklist_id,))
        row = cur.fetchone()
        if not row:
            return None
        cu_name, po_no, rev_no, doc_no, last_rev = row[0], row[1], row[2], row[3], row[4]
        if last_rev is not None:
            is_latest = (str(last_rev).strip().upper() == "Y")
        else:
            cur.execute("SELECT MAX(ISNULL(RevNo, 0)) FROM dbo.POChecklist WHERE CU_NAME = ? AND po_no = ?", (cu_name, po_no))
            max_rev = cur.fetchone()[0] or 0
            is_latest = (rev_no == max_rev)
        return {"rev_no": rev_no, "doc_no": doc_no, "is_latest": is_latest}


def insert_checklist(cleaned):
    cols = ", ".join(ALL_FIELDS) + ", created_at"
    placeholders = ", ".join(["?"] * len(ALL_FIELDS)) + ", DATEADD(minute, 330, GETUTCDATE())"
    values = [cleaned[f] for f in ALL_FIELDS]
    with get_connection() as conn:
        cur = conn.cursor()
        if cleaned.get("DocNo"):
            cur.execute("UPDATE dbo.POChecklist SET LastRev = 'N' WHERE DocNo = ?", (cleaned["DocNo"],))
        cur.execute(f"INSERT INTO dbo.POChecklist ({cols}) OUTPUT INSERTED.id VALUES ({placeholders})", values)
        new_id = cur.fetchone()[0]
        if not cleaned.get("DocNo"):
            cur.execute("UPDATE dbo.POChecklist SET DocNo = ? WHERE id = ?", (new_id, new_id))
            cleaned["DocNo"] = new_id
        conn.commit()
    return new_id


def update_checklist_by_id(checklist_id, username, cleaned):
    set_clause = ", ".join([f"{f} = ?" for f in ALL_FIELDS]) + ", updated_at = DATEADD(minute, 330, GETUTCDATE())"
    values = [cleaned[f] for f in ALL_FIELDS] + [checklist_id, username]
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(f"UPDATE dbo.POChecklist SET {set_clause} WHERE id = ? AND prepared_by = ?", values)
        updated = cur.rowcount > 0
        conn.commit()
    return updated


def delete_checklist_by_id(checklist_id, username):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM dbo.POChecklist WHERE id = ? AND prepared_by = ?", (checklist_id, username))
        deleted = cur.rowcount > 0
        conn.commit()
    return deleted
