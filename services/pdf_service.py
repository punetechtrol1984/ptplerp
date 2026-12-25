import io
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))
from xhtml2pdf import pisa


def build_bw_checklist_html(d):
    def v(key):
        val = d.get(key)
        return "&nbsp;" if val in (None, "") else str(val)

    def fmt_date(key):
        val = d.get(key)
        if val in (None, ""):
            return "&nbsp;"
        s = str(val).strip()
        if len(s) >= 10 and s[4] == "-" and s[7] == "-":
            return f"{s[8:10]}-{s[5:7]}-{s[0:4]}"
        return s

    def doc_lines(key, allowed):
        raw = d.get(key) or ""
        selected = {s.strip() for s in str(raw).split(",") if s.strip()}
        lines = [item for item in allowed if item in selected]
        return "<br>".join(lines) if lines else "&nbsp;"

    r_col2 = doc_lines("docs_before_manufacturing", ["GAD Approval", "QAP Approval", "GAD For Reference only"])
    r_col3 = doc_lines("docs_before_manufacturing", ["ABG", "Advance receipt"])
    r1_col2 = doc_lines("docs_prior_to_despatch", ["Despatch Clearance", "SEZ", "PBG"])
    r1_col3 = doc_lines("docs_prior_to_despatch", ["Road Permit", "Packing List"])
    r2_col1 = doc_lines("docs_from_factory", ["TC", "TPIA-Insp Release note", "MTC"])
    r2_col2_docs = doc_lines("docs_from_factory", ["COC", "IBR"])
    r2_col2 = f"No. of copies of Manuals: {v('doc_manuals_copies')}" + (f"<br>{r2_col2_docs}" if r2_col2_docs != "&nbsp;" else "")

    created_at_val = d.get("created_at")
    if created_at_val:
        try:
            dt = datetime.fromisoformat(str(created_at_val).replace("Z", "+00:00"))
            now_str = dt.strftime("%d-%m-%Y %I:%M %p")
        except Exception:
            now_str = datetime.now(IST).strftime("%d-%m-%Y %I:%M %p")
    else:
        now_str = datetime.now(IST).strftime("%d-%m-%Y %I:%M %p")
    po_id = d.get("DocNo") or d.get("id") or ""
    rev_no = int(float(d.get("RevNo"))) if d.get("RevNo") is not None else 0
    po_id_text = f"SR NO : {po_id} &nbsp; RevNo: {rev_no}" if po_id else f"RevNo: {rev_no}"
    return f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><style>
  body {{ font-family: Arial, sans-serif; font-size: 12px; color: #000; background: #fff; margin: 10px; }}
  table {{ width: 100%; border-collapse: collapse; margin-bottom: 5px; table-layout: fixed; }}
  th, td {{ border: 1px solid #000; padding: 4px 6px; text-align: left; vertical-align: top; word-wrap: break-word; font-size: 11px; }}
  th {{ background: #e5e5e5; font-weight: bold; }}
</style></head>
<body>
  <table style="width:100%; border-collapse:collapse; margin-bottom:6px; background:#e5e5e5;">
    <tr>
      <td style="width:20%; border:1px solid #000; border-right:none; text-align:left; background:#e5e5e5; font-size:10px; font-weight:bold; padding:4px; white-space:nowrap;">{po_id_text}</td>
      <td style="width:60%; border-top:1px solid #000; border-bottom:1px solid #000; border-left:none; border-right:none; text-align:center; background:#e5e5e5; font-size:15px; font-weight:bold; padding:5px;">CHECK LIST COVER NOTE</td>
      <td style="width:20%; border:1px solid #000; border-left:none; text-align:right; background:#e5e5e5; font-size:10px; font-weight:bold; padding:4px; white-space:nowrap;">{now_str}</td>
    </tr>
  </table>
  <table>
    <tr><th style="width:18%">CUSTOMER</th><td colspan="5">{v('customer')}</td></tr>
    <tr><th>PO NO</th><td>{v('po_no')}</td><th>PO Date</th><td>{fmt_date('po_date')}</td><th>Sales Unit</th><td>{v('sales_unit')}</td></tr>
    <tr><th>Our Ref NO</th><td>{v('our_ref_no')}</td><th>Ref Date</th><td>{fmt_date('reference_date')}</td><th>Distributed Involvement</th><td>{v('distributed_involvement')}</td></tr>
    <tr><th>Industry Type</th><td colspan="5">{v('industry_type')}</td></tr>
  </table>
  <table>
    <tr>
      <th style="width:28%">Product Name / Description</th>
      <th style="width:9%">Total QTY</th>
      <th style="width:13%">Total PO Value</th>
      <th style="width:10%">Discount %</th>
      <th style="width:13%">Discounted Price</th>
      <th style="width:11%">Effective Discount %</th>
      <th style="width:16%">Remark</th>
    </tr>
    <tr><td>{v('product_name')}</td><td>{v('total_qty')}</td><td>{v('total_po_value')}</td><td>{v('discount')}</td><td>{v('discounted_price')}</td><td>{v('effective_discount')}</td><td>{v('remark')}</td></tr>
  </table>
  <table>
    <tr><th style="width:24%">A) Payment Terms</th><td colspan="5">{v('payment_terms')}</td></tr>
    <tr><th>B) LD Applicable</th><td>{v('ld_applicable')}</td><th>LD Description</th><td colspan="3">{v('ld_details')}</td></tr>
    <tr><th>C) Bank Guarantee</th><td>{v('bank_guarantee')}</td><th>C1) CPG</th><td>{v('c1_cpg')}</td><th>Format Enclosed</th><td>{v('format_enclosed')}</td></tr>
    <tr><th>D) Advance Received</th><td colspan="5">{v('advance_received')}</td></tr>
    <tr><th>E) Price Basis (Ex works)</th><td>{v('price_basis')}</td><th>Freight</th><td>{v('freight')}</td><th>Freight Mode</th><td>{v('freight_mode')}</td></tr>
    <tr><th>F) Packing Charges</th><td colspan="2">{v('packing_charges')}</td><th>Packing Type</th><td colspan="2">{v('packing_Type')}</td></tr>
    <tr><th>G) Transit Insurance</th><td colspan="2">{v('transit_insurance')}</td><th>H) Pre-Despatch Intimation</th><td colspan="2">{v('pre_despatch_intimation')}</td></tr>
    <tr><th>I) Transportation</th><td colspan="2">{v('transportation')}</td><th>J) Name of Transporter</th><td colspan="2">{v('name_of_transporter')}</td></tr>
    <tr><th>K) Delivery Period</th><td colspan="2">{v('delivery_period')}</td><th>L) Warranty</th><td colspan="2">{v('warranty')}</td></tr>
    <tr>
      <th>M) Taxes/Duties</th>
      <td colspan="5" style="padding:0;">
        <table style="width:100%; border-collapse:collapse; margin:0;">
          <tr>
            <th style="border-top:none; border-left:none;">GST (%)</th><td colspan="5" style="border-top:none; border-right:none;">{v('gst_percent')}</td>
          </tr>
          <tr>
            <th style="border-left:none; border-bottom:none;">SEZ (%)</th><td style="border-bottom:none;">{v('tax_sez')}</td>
            <th style="border-bottom:none;">ME</th><td style="border-bottom:none;">{v('tax_me')}</td>
            <th style="border-bottom:none;">PO/TAX confirms</th><td style="border-right:none; border-bottom:none;">{v('po_tax_confirms')}</td>
          </tr>
        </table>
      </td>
    </tr>
    <tr><th>N) GST NO BILL TO</th><td colspan="2">{v('gst_no_bill_to')}</td><th>N1) GST NO SHIP TO</th><td colspan="2">{v('gst_no_ship_to')}</td></tr>
    <tr><th colspan="3">N2) BILL TO PARTY FULL BILLING ADDRESS WITH PIN CODE</th><th colspan="3">N3) SHIP TO PARTY FULL SHIPPING ADDRESS WITH PIN CODE</th></tr>
    <tr><td colspan="3">{v('bill_to_party')}</td><td colspan="3">{v('ship_to_party')}</td></tr>
    <tr><th colspan="3">O) OA Points (Technical / Commercial Deviation) to be intimated to customer</th><th colspan="3">P) Special instruction to booking from field engineer/Channel Partner</th></tr>
    <tr><td colspan="3">{v('oa_points')}</td><td colspan="3">{v('special_instruction')}</td></tr>
    <tr><th>Q) Inspection</th><td>{v('inspection')}</td><th>Inspection by</th><td>{v('inspection_charges')}</td><th>TPI Charges</th><td>{v('tpi_charges')}</td></tr>
    <tr><th>Q1) Inspection Agency Details</th><td colspan="5">{v('inspection_agency_details')}</td></tr>
    <tr><th colspan="6">R) Documents required before manufacturing</th></tr>
    <tr>
      <td colspan="2">SPADA: {v('doc_spada')}</td>
      <td colspan="2">{r_col2}</td>
      <td colspan="2">{r_col3}</td>
    </tr>
    <tr><th colspan="6">R1) Documents required prior to despatch</th></tr>
    <tr>
      <td colspan="2">&nbsp;</td>
      <td colspan="2">{r1_col2}</td>
      <td colspan="2">{r1_col3}</td>
    </tr>
    <tr><th colspan="6">R2) Documents required from Factory (to be provided by factory during execution)</th></tr>
    <tr>
      <td colspan="2">{r2_col1}</td>
      <td colspan="4">{r2_col2}</td>
    </tr>
    <tr><th>Prepared By</th><td colspan="5">{v('prepared_by')}</td></tr>
  </table>
</body></html>"""


def render_checklist_pdf(data):
    bw_html = build_bw_checklist_html(data)
    pdf_buffer = io.BytesIO()
    pisa_status = pisa.CreatePDF(io.StringIO(bw_html), dest=pdf_buffer)
    if pisa_status.err:
        return None
    return pdf_buffer.getvalue()
