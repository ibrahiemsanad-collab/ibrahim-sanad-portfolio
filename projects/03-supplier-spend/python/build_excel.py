"""Build the Excel workbook for project 3: live formulas over the order extract.

Sheets
- POs            one row per complete purchase order
- Lines          one row per purchase order line (the extract the formulas read)
- VendorProduct  the approved supplier list per part (product_vendor master)
- VendorSummary  SUMIFS / COUNTIFS / RANK / SUMIF cumulative Pareto per supplier
- ProductSpend   spend and approved-supplier count per part, with a SUMPRODUCT min/max spread
                 (SUMPRODUCT keeps it array-free; the cheapest is taken as 1/max(1/price),
                 which both Excel and LibreOffice evaluate the same way)
- KPIs           totals, shares and rates, all as formulas

Run: python3 python/build_excel.py
"""
from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "adventureworks.duckdb"
XLSX = ROOT / "excel" / "supplier_spend.xlsx"

INK2 = "FF6B6366"
RULE = "FFE3DEDB"

HEAD_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFFFF")
HEAD_FILL = PatternFill("solid", fgColor="FF2F7F74")
THIN = Side(style="thin", color=RULE)
BORDER = Border(bottom=THIN)


def head(ws, headers: list[str], widths: list[int]) -> None:
    ws.append(headers)
    for cell in ws[1]:
        cell.font = HEAD_FONT
        cell.fill = HEAD_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    ws.row_dimensions[1].height = 20


def main() -> None:
    con = duckdb.connect(str(DB), read_only=True)
    pos = con.execute("""
        SELECT po_id, vendor, order_date::DATE AS order_date, subtotal
        FROM purchase_order h JOIN vendor v USING (vendor_id)
        WHERE status = 4 ORDER BY order_date, po_id
    """).df()
    lines = con.execute("""
        SELECT po_id, order_date::DATE AS order_date, vendor, product, part_family,
               order_qty, unit_price, line_total, rejected_qty
        FROM po_lines WHERE status = 4 ORDER BY order_date, po_id, line_id
    """).df()
    pv = con.execute("""
        SELECT p.product_id, p.product, v.vendor, pv.last_receipt_cost, pv.lead_time_days
        FROM product_vendor pv
        JOIN product p USING (product_id)
        JOIN vendor v ON v.vendor_id = pv.vendor_id
        ORDER BY p.product, pv.last_receipt_cost
    """).df()
    prod = con.execute("""
        SELECT product_id, product, part_family, SUM(line_total) AS spend
        FROM po_lines WHERE status = 4 GROUP BY 1, 2, 3 ORDER BY spend DESC
    """).df()
    con.close()

    wb = Workbook()

    ws = wb.active
    ws.title = "POs"
    head(ws, ["PO", "Vendor", "Order date", "SubTotal"], [8, 34, 12, 14])
    for r in pos.itertuples(index=False):
        ws.append([int(r.po_id), r.vendor, r.order_date, float(r.subtotal)])
    for row in range(2, len(pos) + 2):
        ws[f"C{row}"].number_format = "yyyy-mm-dd"
        ws[f"D{row}"].number_format = "#,##0.00"
    n_pos = len(pos)

    ws_l = wb.create_sheet("Lines")
    head(ws_l, ["PO", "Order date", "Vendor", "Product", "Part family", "Qty",
                "Unit price", "Line total", "Rejected"], [8, 12, 34, 24, 22, 7, 12, 14, 9])
    for r in lines.itertuples(index=False):
        ws_l.append([int(r.po_id), r.order_date, r.vendor, r.product, r.part_family,
                     int(r.order_qty), float(r.unit_price), float(r.line_total), int(r.rejected_qty)])
    n_lines = len(lines)
    for row in range(2, n_lines + 2):
        ws_l[f"B{row}"].number_format = "yyyy-mm-dd"
        ws_l[f"G{row}"].number_format = "0.0000"
        ws_l[f"H{row}"].number_format = "#,##0.00"

    ws_pv = wb.create_sheet("VendorProduct")
    head(ws_pv, ["Product ID", "Product", "Vendor", "Last receipt cost", "Lead time days"],
         [10, 24, 34, 17, 14])
    for r in pv.itertuples(index=False):
        ws_pv.append([int(r.product_id), r.product, r.vendor,
                      float(r.last_receipt_cost), int(r.lead_time_days)])
    n_pv = len(pv)

    # ---- VendorSummary ---------------------------------------------------
    ws_v = wb.create_sheet("VendorSummary")
    head(ws_v, ["Vendor", "Spend", "Orders", "Parts", "Share", "Rank", "Cumulative share",
                "Avg order", "Lead time (days)", "Rejected units"],
         [34, 14, 9, 8, 9, 7, 15, 12, 16, 13])
    vendors = lines.groupby("vendor")["line_total"].sum().sort_values(ascending=False).index.tolist()
    n_v = len(vendors)
    for i, name in enumerate(vendors, start=2):
        ws_v.cell(row=i, column=1, value=name)
        ws_v.cell(row=i, column=2, value=f'=SUMIFS(Lines!$H$2:$H${n_lines+1},Lines!$C$2:$C${n_lines+1},$A{i})')
        ws_v.cell(row=i, column=3, value=f'=COUNTIFS(POs!$B$2:$B${n_pos+1},$A{i})')
        ws_v.cell(row=i, column=4, value=f'=COUNTIFS(VendorProduct!$C$2:$C${n_pv+1},$A{i})')
        ws_v.cell(row=i, column=5, value=f'=IFERROR($B{i}/SUM($B$2:$B${n_v+1}),0)')
        ws_v.cell(row=i, column=6, value=f'=RANK($B{i},$B$2:$B${n_v+1},0)')
        ws_v.cell(row=i, column=7, value=f'=IFERROR(SUMIF($F$2:$F${n_v+1},"<="&$F{i},$B$2:$B${n_v+1})/SUM($B$2:$B${n_v+1}),0)')
        ws_v.cell(row=i, column=8, value=f'=IFERROR($B{i}/$C{i},0)')
        ws_v.cell(row=i, column=9, value=f'=IFERROR(AVERAGEIF(VendorProduct!$C$2:$C${n_pv+1},$A{i},VendorProduct!$E$2:$E${n_pv+1}),"")')
        ws_v.cell(row=i, column=10, value=f'=SUMIFS(Lines!$I$2:$I${n_lines+1},Lines!$C$2:$C${n_lines+1},$A{i})')
    total = n_v + 2
    ws_v.cell(row=total, column=1, value="Total").font = Font(bold=True)
    ws_v.cell(row=total, column=2, value=f"=SUM($B$2:$B${n_v+1})").font = Font(bold=True)
    ws_v.cell(row=total, column=3, value=f"=SUM($C$2:$C${n_v+1})").font = Font(bold=True)
    ws_v.cell(row=total, column=10, value=f"=SUM($J$2:$J${n_v+1})").font = Font(bold=True)
    for col, fmt in {2: "#,##0", 5: "0.0%", 7: "0.0%", 8: "#,##0", 9: "0.0", 10: "#,##0"}.items():
        letter = get_column_letter(col)
        for row in range(2, total + 1):
            ws_v[f"{letter}{row}"].number_format = fmt

    # ---- ProductSpend ----------------------------------------------------
    ws_p = wb.create_sheet("ProductSpend")
    head(ws_p, ["Product ID", "Product", "Part family", "Spend", "Units",
                "Approved suppliers", "Cheapest price", "Dearest price", "Spread",
                "Avg price paid", "Gap to cheapest"],
         [10, 24, 22, 14, 9, 18, 14, 14, 10, 15, 15])
    n_p = len(prod)
    for i, r in enumerate(prod.itertuples(index=False), start=2):
        ws_p.cell(row=i, column=1, value=int(r.product_id))
        ws_p.cell(row=i, column=2, value=r.product)
        ws_p.cell(row=i, column=3, value=r.part_family)
        ws_p.cell(row=i, column=4, value=float(r.spend))
        ws_p.cell(row=i, column=5, value=f'=SUMIFS(Lines!$F$2:$F${n_lines+1},Lines!$D$2:$D${n_lines+1},$B{i})')
        ws_p.cell(row=i, column=6, value=f'=COUNTIFS(VendorProduct!$A$2:$A${n_pv+1},$A{i})')
        ws_p.cell(row=i, column=7,
                  value=f'=1/SUMPRODUCT(MAX((VendorProduct!$A$2:$A${n_pv+1}=$A{i})/VendorProduct!$D$2:$D${n_pv+1}))')
        ws_p.cell(row=i, column=8,
                  value=f'=SUMPRODUCT(MAX((VendorProduct!$A$2:$A${n_pv+1}=$A{i})*VendorProduct!$D$2:$D${n_pv+1}))')
        ws_p.cell(row=i, column=9, value=f'=IFERROR(($H{i}-$G{i})/$G{i},0)')
        ws_p.cell(row=i, column=10, value=f'=IFERROR($D{i}/$E{i},0)')
        ws_p.cell(row=i, column=11, value=f'=IF($F{i}>1,$D{i}-$G{i}*$E{i},0)')
    for col, fmt in {4: "#,##0", 5: "#,##0", 7: "#,##0.00", 8: "#,##0.00",
                     9: "0.0%", 10: "#,##0.00", 11: "#,##0"}.items():
        letter = get_column_letter(col)
        for row in range(2, n_p + 2):
            ws_p[f"{letter}{row}"].number_format = fmt

    # ---- KPIs ------------------------------------------------------------
    ws_k = wb.create_sheet("KPIs")
    head(ws_k, ["Measure", "Value"], [34, 18])
    rows = [
        ("Spend (complete POs)", f"=SUM(Lines!$H$2:$H${n_lines+1})", "#,##0"),
        ("Orders", f"=COUNTA(POs!$A$2:$A${n_pos+1})", "#,##0"),
        ("Lines", f"=COUNTA(Lines!$A$2:$A${n_lines+1})", "#,##0"),
        ("Suppliers with spend", f"=COUNTA(VendorSummary!$A$2:$A${n_v+1})", "0"),
        ("Parts bought", f"=COUNTA(ProductSpend!$A$2:$A${n_p+1})", "0"),
        ("Units bought", f"=SUM(Lines!$F$2:$F${n_lines+1})", "#,##0"),
        ("Top supplier share", f"=MAX(VendorSummary!$E$2:$E${n_v+1})", "0.0%"),
        ("Top 5 share", f'=SUMIF(VendorSummary!$F$2:$F${n_v+1},"<=5",VendorSummary!$E$2:$E${n_v+1})', "0.0%"),
        ("Suppliers to reach 80%", f'=COUNTIF(VendorSummary!$G$2:$G${n_v+1},"<0.8")+1', "0"),
        ("Single-sourced parts", f'=COUNTIF(ProductSpend!$F$2:$F${n_p+1},1)', "0"),
        ("Spend on single-sourced parts",
         f'=SUMIF(ProductSpend!$F$2:$F${n_p+1},1,ProductSpend!$D$2:$D${n_p+1})', "#,##0"),
        ("Single-sourced share", "=IFERROR(B12/B2,0)", "0.0%"),
        ("Spend in multi-source parts",
         f'=SUMIF(ProductSpend!$F$2:$F${n_p+1},">1",ProductSpend!$D$2:$D${n_p+1})', "#,##0"),
        ("Price gap to cheapest approved supplier",
         f'=SUMIF(ProductSpend!$F$2:$F${n_p+1},">1",ProductSpend!$K$2:$K${n_p+1})', "#,##0"),
        ("Price gap as share of that spend", "=IFERROR(B15/B14,0)", "0.00%"),
        ("Units rejected", f"=SUM(Lines!$I$2:$I${n_lines+1})", "#,##0"),
        ("Rejected share of units", "=IFERROR(B17/B7,0)", "0.00%"),
    ]
    for i, (label, formula, fmt) in enumerate(rows, start=2):
        ws_k.cell(row=i, column=1, value=label).border = BORDER
        c = ws_k.cell(row=i, column=2, value=formula)
        c.number_format = fmt
        c.border = BORDER

    XLSX.parent.mkdir(exist_ok=True)
    wb.save(XLSX)
    print(f"wrote {XLSX} ({n_pos:,} POs, {n_lines:,} lines, {n_v} vendors, {n_p} products, {n_pv} vendor-parts)")


if __name__ == "__main__":
    main()
