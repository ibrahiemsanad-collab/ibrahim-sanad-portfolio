"""Build the Excel workbook: live formulas over an order extract, not pasted numbers.

Sheets
- Orders        one row per reseller order (the extract every formula reads)
- RepCustomer   one row per rep-customer pair, so distinct customers can be counted
- RepSummary    SUMIFS / COUNTIFS / RANK / INDEX-MATCH per rep
- QuotaPanel    the rep-quarter panel with attainment computed in the sheet
- KPIs         totals and rates, all as formulas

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
OUT = ROOT / "outputs"
XLSX = ROOT / "excel" / "rep_performance.xlsx"

INK = "FF251F21"
INK2 = "FF6B6366"
TEAL = "FF2F7F74"
SAND = "FFF6F2EF"
RULE = "FFE3DEDB"

HEAD_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFFFF")
HEAD_FILL = PatternFill("solid", fgColor="FF2F7F74")
THIN = Side(style="thin", color=RULE)
BORDER = Border(bottom=THIN)


def write_table(ws, header: list[str], rows: list[list], widths: list[int], number_formats: dict[int, str] | None = None) -> None:
    ws.append(header)
    for cell in ws[1]:
        cell.font = HEAD_FONT
        cell.fill = HEAD_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for r in rows:
        ws.append(r)
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    ws.row_dimensions[1].height = 20
    if number_formats:
        for col, fmt in number_formats.items():
            letter = get_column_letter(col)
            for row in range(2, len(rows) + 2):
                ws[f"{letter}{row}"].number_format = fmt


def main() -> None:
    con = duckdb.connect(str(DB), read_only=True)
    orders = con.execute("""
        SELECT order_id, order_date::DATE AS order_date, rep_name, territory,
               customer_id, subtotal
        FROM sales ORDER BY order_date, order_id
    """).df()
    pairs = con.execute("""
        SELECT DISTINCT rep_name, customer_id FROM sales ORDER BY rep_name, customer_id
    """).df()
    con.close()

    rep_att = pd.read_csv(OUT / "03_rep_attainment_summary.csv")
    panel = pd.read_csv(OUT / "02_quota_attainment.csv")

    wb = Workbook()

    # ---- Orders ----------------------------------------------------------
    ws = wb.active
    ws.title = "Orders"
    write_table(
        ws,
        ["Order ID", "Order date", "Rep", "Territory", "Customer ID", "SubTotal"],
        orders.values.tolist(),
        [10, 12, 24, 26, 12, 13],
        {2: "yyyy-mm-dd", 6: "#,##0.00"},
    )
    n_orders = len(orders)

    # ---- RepCustomer -----------------------------------------------------
    ws_pairs = wb.create_sheet("RepCustomer")
    write_table(ws_pairs, ["Rep", "Customer ID"], pairs.values.tolist(), [24, 12])

    # ---- RepSummary ------------------------------------------------------
    ws_rep = wb.create_sheet("RepSummary")
    names = rep_att.sort_values("revenue", ascending=False)["rep_name"].tolist()
    header = ["Rep", "Revenue", "Orders", "Customers", "Avg order", "Share of revenue",
              "Revenue rank", "Attainment", "Quarters covered", "Quarters at quota"]
    ws_rep.append(header)
    for cell in ws_rep[1]:
        cell.font = HEAD_FONT
        cell.fill = HEAD_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center")

    last = n_orders + 1
    for i, name in enumerate(names, start=2):
        ws_rep.cell(row=i, column=1, value=name)
        ws_rep.cell(row=i, column=2, value=f'=SUMIFS(Orders!$F$2:$F${last},Orders!$C$2:$C${last},$A{i})')
        ws_rep.cell(row=i, column=3, value=f'=COUNTIFS(Orders!$C$2:$C${last},$A{i})')
        ws_rep.cell(row=i, column=4, value=f'=COUNTIFS(RepCustomer!$A$2:$A${len(pairs)+1},$A{i})')
        ws_rep.cell(row=i, column=5, value=f'=IFERROR($B{i}/$C{i},0)')
        ws_rep.cell(row=i, column=6, value=f'=IFERROR($B{i}/SUM($B$2:$B${len(names)+1}),0)')
        ws_rep.cell(row=i, column=7, value=f'=RANK($B{i},$B$2:$B${len(names)+1},0)')
        ws_rep.cell(row=i, column=8,
                    value=f'=IFERROR(INDEX(RepAttainment!$B$2:$B${len(rep_att)+1},'
                          f'MATCH($A{i},RepAttainment!$A$2:$A${len(rep_att)+1},0)),"")')
        ws_rep.cell(row=i, column=9,
                    value=f'=IFERROR(INDEX(RepAttainment!$C$2:$C${len(rep_att)+1},'
                          f'MATCH($A{i},RepAttainment!$A$2:$A${len(rep_att)+1},0)),"")')
        ws_rep.cell(row=i, column=10,
                    value=f'=IFERROR(INDEX(RepAttainment!$D$2:$D${len(rep_att)+1},'
                          f'MATCH($A{i},RepAttainment!$A$2:$A${len(rep_att)+1},0)),"")')

    total_row = len(names) + 2
    ws_rep.cell(row=total_row, column=1, value="Total / team").font = Font(bold=True)
    ws_rep.cell(row=total_row, column=2, value=f"=SUM($B$2:$B${total_row-1})").font = Font(bold=True)
    ws_rep.cell(row=total_row, column=3, value=f"=SUM($C$2:$C${total_row-1})").font = Font(bold=True)
    ws_rep.cell(row=total_row, column=4, value=f"=SUM($D$2:$D${total_row-1})").font = Font(bold=True)
    ws_rep.cell(row=total_row, column=5, value=f"=IFERROR($B{total_row}/$C{total_row},0)").font = Font(bold=True)
    ws_rep.cell(row=total_row, column=6, value=f"=SUM($F$2:$F${total_row-1})").font = Font(bold=True)

    for col, fmt in {2: "#,##0", 5: "#,##0", 6: "0.0%", 8: "0.0%", 9: "0", 10: "0"}.items():
        letter = get_column_letter(col)
        for row in range(2, total_row + 1):
            ws_rep[f"{letter}{row}"].number_format = fmt
    ws_rep.cell(row=total_row + 2, column=1,
                value="Customers counts per rep: a customer who bought through two reps appears under both "
                      f"({len(pairs):,} rep-customer pairs, {len(orders.customer_id.unique()):,} distinct customers).")
    ws_rep.cell(row=total_row + 2, column=1).font = Font(italic=True, size=9, color=INK2)
    for i, w in enumerate([24, 14, 9, 11, 12, 15, 12, 11, 16, 17], start=1):
        ws_rep.column_dimensions[get_column_letter(i)].width = w
    ws_rep.freeze_panes = "A2"
    ws_rep.row_dimensions[1].height = 20

    # ---- RepAttainment (values from the quota query) ---------------------
    ws_att = wb.create_sheet("RepAttainment")
    write_table(
        ws_att,
        ["Rep", "Attainment", "Quarters covered", "Quarters at quota", "Revenue", "Quota"],
        [[r.rep_name, r.attainment_pct / 100, int(r.periods), int(r.periods_hit),
          float(r.revenue), float(r.quota)] for r in rep_att.itertuples()],
        [24, 12, 16, 17, 15, 15],
        {2: "0.0%", 5: "#,##0", 6: "#,##0"},
    )

    # ---- QuotaPanel ------------------------------------------------------
    ws_q = wb.create_sheet("QuotaPanel")
    ws_q.append(["Rep", "Period start", "Period end", "Quota", "Revenue", "Attainment", "Hit quota"])
    for cell in ws_q[1]:
        cell.font = HEAD_FONT
        cell.fill = HEAD_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for i, r in enumerate(panel.itertuples(), start=2):
        ws_q.cell(row=i, column=1, value=r.rep_name)
        ws_q.cell(row=i, column=2, value=pd.to_datetime(r.period_start).date())
        ws_q.cell(row=i, column=3, value=pd.to_datetime(r.period_end).date())
        ws_q.cell(row=i, column=4, value=float(r.quota)).number_format = "#,##0"
        ws_q.cell(row=i, column=5, value=float(r.revenue)).number_format = "#,##0"
        ws_q.cell(row=i, column=6, value=f"=IFERROR($E{i}/$D{i},0)").number_format = "0.0%"
        ws_q.cell(row=i, column=7, value=f'=IF($E{i}>=$D{i},"yes","no")')
        ws_q.cell(row=i, column=2).number_format = "yyyy-mm-dd"
        ws_q.cell(row=i, column=3).number_format = "yyyy-mm-dd"
    for i, w in enumerate([24, 12, 12, 13, 13, 11, 10], start=1):
        ws_q.column_dimensions[get_column_letter(i)].width = w
    ws_q.freeze_panes = "A2"

    # ---- KPIs ------------------------------------------------------------
    ws_k = wb.create_sheet("KPIs")
    last_panel = len(panel) + 1
    rows = [
        ("Revenue (reseller orders)", f"=SUM(RepSummary!$B$2:$B${total_row-1})", "#,##0"),
        ("Orders", f"=SUM(RepSummary!$C$2:$C${total_row-1})", "#,##0"),
        ("Reps", f"=COUNTA(RepSummary!$A$2:$A${total_row-1})", "0"),
        ("Average order value", "=IFERROR(B2/B3,0)", "#,##0"),
        ("Quota (rep-quarters covered)", f"=SUM(QuotaPanel!$D$2:$D${last_panel})", "#,##0"),
        ("Revenue in quota periods", f"=SUM(QuotaPanel!$E$2:$E${last_panel})", "#,##0"),
        ("Team attainment", "=IFERROR(B7/B6,0)", "0.0%"),
        ("Rep-quarters covered", f"=COUNTA(QuotaPanel!$A$2:$A${last_panel})", "0"),
        ("Rep-quarters at or above quota", f'=COUNTIF(QuotaPanel!$G$2:$G${last_panel},"yes")', "0"),
        ("Share of rep-quarters at quota", "=IFERROR(B10/B9,0)", "0.0%"),
    ]
    ws_k.append(["Measure", "Value"])
    for cell in ws_k[1]:
        cell.font = HEAD_FONT
        cell.fill = HEAD_FILL
        cell.alignment = Alignment(horizontal="center")
    for i, (label, formula, fmt) in enumerate(rows, start=2):
        ws_k.cell(row=i, column=1, value=label)
        c = ws_k.cell(row=i, column=2, value=formula)
        c.number_format = fmt
    ws_k.column_dimensions["A"].width = 32
    ws_k.column_dimensions["B"].width = 16
    for i in range(2, len(rows) + 2):
        ws_k.cell(row=i, column=1).border = BORDER
        ws_k.cell(row=i, column=2).border = BORDER

    XLSX.parent.mkdir(exist_ok=True)
    wb.save(XLSX)
    print("wrote", XLSX, f"({n_orders:,} orders, {len(pairs):,} rep-customer pairs, {len(panel)} quota rows)")


if __name__ == "__main__":
    main()
