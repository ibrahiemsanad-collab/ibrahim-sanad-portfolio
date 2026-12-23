"""Build the Excel workbook: a daily extract plus live formulas on top of it.

Every number on the Monthly, Countries and Summary sheets is an Excel formula
(SUMIFS, RANK.EQ, INDEX/MATCH, SUMPRODUCT) that recalculates from DailySales,
so the workbook proves the figures instead of pasting them.

Run: python3 python/build_excel.py
"""
from pathlib import Path

import duckdb
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

DB = "data/retail.duckdb"
OUT = Path("excel/retail_revenue_analysis.xlsx")

INK = "FF251F21"
HEAD_FILL = PatternFill("solid", fgColor="FF2F7F74")
BAND_FILL = PatternFill("solid", fgColor="FFF6F2EF")
THIN = Side(style="thin", color="FFE3DEDB")
BORDER = Border(bottom=THIN)

REGIONS = {
    "UK & Ireland": ["United Kingdom", "EIRE", "Channel Islands"],
    "Europe": [
        "Austria", "Belgium", "Cyprus", "Czech Republic", "Denmark", "European Community",
        "Finland", "France", "Germany", "Greece", "Iceland", "Italy", "Lithuania", "Malta",
        "Netherlands", "Norway", "Poland", "Portugal", "Spain", "Sweden", "Switzerland",
    ],
    "Middle East": ["Bahrain", "Israel", "Lebanon", "Saudi Arabia", "United Arab Emirates"],
    "Asia & Pacific": ["Australia", "Hong Kong", "Japan", "Korea", "Singapore", "Thailand"],
    "Americas & Africa": ["Bermuda", "Brazil", "Canada", "Nigeria", "RSA", "USA", "West Indies"],
    "Unspecified": ["Unspecified"],
}


def load_daily() -> pd.DataFrame:
    con = duckdb.connect(DB, read_only=True)
    daily = con.execute(
        """
        SELECT CAST(invoice_date AS DATE) AS sale_date,
               country,
               COUNT(DISTINCT invoice) AS invoices,
               SUM(quantity)           AS units,
               SUM(quantity * price) AS revenue
        FROM sales
        GROUP BY 1, 2
        ORDER BY 1, 2
        """
    ).df()
    monthly = con.execute(Path("sql/01_monthly_revenue.sql").read_text()).df()
    country = con.execute(Path("sql/02_country_share.sql").read_text()).df()
    con.close()
    return daily, monthly, country


def style_header(ws, ncols: int, row: int = 1) -> None:
    for col in range(1, ncols + 1):
        cell = ws.cell(row=row, column=col)
        cell.font = Font(bold=True, color="FFFFFFFF", size=10)
        cell.fill = HEAD_FILL
        cell.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[row].height = 22
    ws.freeze_panes = ws.cell(row=row + 1, column=1)


def main() -> None:
    daily, monthly, country = load_daily()
    wb = Workbook()

    # ---------------- DailySales ----------------
    ws = wb.active
    ws.title = "DailySales"
    ws.append(["Date", "Country", "Invoices", "Units", "Revenue"])
    for row in daily.itertuples(index=False):
        ws.append([row.sale_date, row.country, int(row.invoices), int(row.units), float(row.revenue)])
    style_header(ws, 5)
    for r in range(2, ws.max_row + 1):
        ws.cell(row=r, column=1).number_format = "yyyy-mm-dd"
        ws.cell(row=r, column=5).number_format = '£#,##0.00'
    ws.column_dimensions["A"].width = 12
    ws.column_dimensions["B"].width = 24
    ws.column_dimensions["C"].width = 10
    ws.column_dimensions["D"].width = 10
    ws.column_dimensions["E"].width = 15
    ws.auto_filter.ref = f"A1:E{ws.max_row}"
    last_daily = ws.max_row

    # ---------------- Monthly ----------------
    ms = wb.create_sheet("Monthly")
    ms.append(["Month", "Invoices", "Units", "Revenue", "Previous month", "Change", "Change %"])
    first = 2
    for i, month in enumerate(monthly["month"]):
        r = first + i
        ms.cell(row=r, column=1, value=pd.Timestamp(month).to_pydatetime())
        ms.cell(row=r, column=1).number_format = "mmm yyyy"
        for col, src in ((2, "C"), (3, "D"), (4, "E")):
            ms.cell(
                row=r,
                column=col,
                value=(
                    f'=SUMIFS(DailySales!${src}:${src},DailySales!$A:$A,">="&$A{r},'
                    f'DailySales!$A:$A,"<="&EOMONTH($A{r},0))'
                ),
            )
        ms.cell(row=r, column=5, value=f'=IF(ROW()={first},"",D{r-1})')
        ms.cell(row=r, column=6, value=f'=IFERROR(D{r}-E{r},"")')
        ms.cell(row=r, column=7, value=f'=IFERROR(D{r}/E{r}-1,"")')
    last = first + len(monthly) - 1
    style_header(ms, 7)
    for r in range(first, last + 1):
        ms.cell(row=r, column=2).number_format = "#,##0"
        ms.cell(row=r, column=3).number_format = "#,##0"
        for c in (4, 5, 6):
            ms.cell(row=r, column=c).number_format = '£#,##0'
        ms.cell(row=r, column=7).number_format = "0.0%"
    for col, width in zip("ABCDEFG", (12, 10, 10, 14, 15, 14, 10)):
        ms.column_dimensions[col].width = width

    # ---------------- Countries ----------------
    cs = wb.create_sheet("Countries")
    cs.append(["Country", "Revenue", "Invoices", "Share of revenue", "Rank", "Region", "Revenue per invoice"])
    for i, row in enumerate(country.itertuples(index=False)):
        r = 2 + i
        cs.cell(row=r, column=1, value=row.country)
        cs.cell(row=r, column=2, value=f'=SUMIFS(DailySales!$E:$E,DailySales!$B:$B,$A{r})')
        cs.cell(row=r, column=3, value=f'=SUMIFS(DailySales!$C:$C,DailySales!$B:$B,$A{r})')
        cs.cell(row=r, column=4, value=f'=IFERROR(B{r}/SUM($B$2:$B${1+len(country)}),"")')
        cs.cell(row=r, column=5, value=f'=RANK(B{r},$B$2:$B${1+len(country)})')
        cs.cell(
            row=r,
            column=6,
            value=(
                f'=IFERROR(INDEX(RegionMap!$B$2:$B${1+sum(len(v) for v in REGIONS.values())},'
                f'MATCH($A{r},RegionMap!$A$2:$A${1+sum(len(v) for v in REGIONS.values())},0)),"Other")'
            ),
        )
        cs.cell(row=r, column=7, value=f'=IFERROR(B{r}/C{r},"")')
    last_country = 1 + len(country)
    style_header(cs, 7)
    for r in range(2, last_country + 1):
        cs.cell(row=r, column=2).number_format = '£#,##0'
        cs.cell(row=r, column=3).number_format = "#,##0"
        cs.cell(row=r, column=4).number_format = "0.0%"
        cs.cell(row=r, column=7).number_format = '£#,##0'
    for col, width in zip("ABCDEFG", (24, 15, 10, 15, 8, 18, 20)):
        cs.column_dimensions[col].width = width
    cs.auto_filter.ref = f"A1:G{last_country}"

    # ---------------- RegionMap ----------------
    rm = wb.create_sheet("RegionMap")
    rm.append(["Country", "Region"])
    for region, countries in REGIONS.items():
        for name in countries:
            rm.append([name, region])
    style_header(rm, 2)
    rm.column_dimensions["A"].width = 24
    rm.column_dimensions["B"].width = 20
    last_region = rm.max_row

    # ---------------- Summary ----------------
    ss = wb.create_sheet("Summary", 0)
    ss["A1"] = "Online Retail II — revenue performance"
    ss["A1"].font = Font(bold=True, size=16, color=INK)
    ss["A2"] = "Every figure below is a formula over the DailySales sheet (cleaned sales lines only)."
    ss["A2"].font = Font(italic=True, size=10, color="FF6B6366")

    rows = [
        ("Total revenue", f"=SUM(Monthly!D2:D{last})", '£#,##0'),
        ("Total invoices", f"=SUM(Monthly!B2:B{last})", "#,##0"),
        ("Average invoice value", "=B4/B5", '£#,##0.00'),
        ("Best month", f"=INDEX(Monthly!$A$2:$A${last},MATCH(MAX(Monthly!$D$2:$D${last}),Monthly!$D$2:$D${last},0))", "mmm yyyy"),
        ("Best month revenue", f"=MAX(Monthly!$D$2:$D${last})", '£#,##0'),
        ("Best month change vs previous", f"=INDEX(Monthly!$G$2:$G${last},MATCH(MAX(Monthly!$D$2:$D${last}),Monthly!$D$2:$D${last},0))", "0.0%"),
        ("United Kingdom share", f'=INDEX(Countries!$D$2:$D${last_country},MATCH("United Kingdom",Countries!$A$2:$A${last_country},0))', "0.0%"),
        ("Top 5 countries share", f"=SUMPRODUCT(LARGE(Countries!$B$2:$B${last_country},{{1,2,3,4,5}}))/SUM(Countries!$B$2:$B${last_country})", "0.0%"),
        (
            "Revenue 1 Jan – 9 Dec 2010",
            f'=SUMIFS(DailySales!$E:$E,DailySales!$A:$A,">="&DATE(2010,1,1),DailySales!$A:$A,"<="&DATE(2010,12,9))',
            '£#,##0',
        ),
        (
            "Revenue 1 Jan – 9 Dec 2011",
            f'=SUMIFS(DailySales!$E:$E,DailySales!$A:$A,">="&DATE(2011,1,1),DailySales!$A:$A,"<="&DATE(2011,12,9))',
            '£#,##0',
        ),
        ("Like-for-like change", "=B13/B12-1", "0.0%"),
        (
            "Sep–Nov 2011 share of 2011 revenue",
            f'=SUMIFS(DailySales!$E:$E,DailySales!$A:$A,">="&DATE(2011,9,1),DailySales!$A:$A,"<="&DATE(2011,11,30))/SUMIFS(DailySales!$E:$E,DailySales!$A:$A,">="&DATE(2011,1,1),DailySales!$A:$A,"<="&DATE(2011,12,9))',
            "0.0%",
        ),
    ]
    r = 4
    for label, formula, fmt in rows:
        ss.cell(row=r, column=1, value=label).font = Font(size=11, color=INK)
        cell = ss.cell(row=r, column=2, value=formula)
        cell.number_format = fmt
        cell.font = Font(size=11, bold=True, color=INK)
        cell.alignment = Alignment(horizontal="left")
        ss.cell(row=r, column=1).border = BORDER
        cell.border = BORDER
        r += 1
    ss.column_dimensions["A"].width = 34
    ss.column_dimensions["B"].width = 22
    ss["A18"] = "Note: the 2011 window stops on 9 December because that is where the data ends."
    ss["A18"].font = Font(italic=True, size=9, color="FF6B6366")

    # ---------------- Notes ----------------
    ns = wb.create_sheet("Notes")
    notes = [
        ("Source", "Online Retail II, UCI Machine Learning Repository (CC BY 4.0)."),
        ("Rows", f"{last_daily:,} daily-by-country rows built from 1,067,371 raw lines."),
        ("Cleaning", "Kept sales only: no cancellation invoices (numbers starting with C), Quantity > 0, Price > 0."),
        ("Sheets", "DailySales holds the extract. Monthly, Countries and Summary recalculate from it with formulas."),
        ("Lookup", "Region uses INDEX/MATCH so the file opens in any Excel version."),
        ("XLOOKUP", 'On Excel 2021 or 365 the same cell is =XLOOKUP($A2,RegionMap!$A:$A,RegionMap!$B:$B,"Other").'),
        ("RANK", "RANK is used here because it opens in every Excel version; RANK.EQ returns the same numbers on 2010 and later."),
        ("Pivot", "To rebuild the pivot view: select DailySales, Insert > PivotTable, rows = Date (grouped by month), values = Sum of Revenue."),
        ("Refresh", "Run python3 python/build_dataset.py then python3 python/build_excel.py to rebuild this file from the raw download."),
    ]
    ns.append(["Item", "Detail"])
    for item, detail in notes:
        ns.append([item, detail])
    style_header(ns, 2)
    ns.column_dimensions["A"].width = 14
    ns.column_dimensions["B"].width = 110
    for r in range(2, ns.max_row + 1):
        ns.cell(row=r, column=2).alignment = Alignment(wrap_text=True, vertical="top")

    OUT.parent.mkdir(exist_ok=True)
    wb.save(OUT)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
