"""Export the flat tables Power BI would import.

sales_flat.csv      one row per reseller order
rep_quarters.csv    the rep-quarter panel
Run: python3 python/export_for_powerbi.py
"""
from __future__ import annotations

from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "adventureworks.duckdb"
OUT = ROOT / "outputs"


def main() -> None:
    con = duckdb.connect(str(DB), read_only=True)
    con.execute(f"""
        COPY (SELECT order_id, order_date::DATE AS order_date, order_month, rep_id, rep_name,
                     territory, region, customer_id, store_name, subtotal, tax, freight, total_due
              FROM sales ORDER BY order_date, order_id)
        TO '{OUT / "sales_flat.csv"}' (HEADER, DELIMITER ',')
    """)
    con.execute(f"""
        COPY (SELECT * FROM rep_quarters ORDER BY period_end, rep_id)
        TO '{OUT / "rep_quarters.csv"}' (HEADER, DELIMITER ',')
    """)
    for name in ("sales_flat.csv", "rep_quarters.csv"):
        rows = con.execute(f"SELECT COUNT(*) FROM read_csv_auto('{OUT / name}')").fetchone()[0]
        print(f"{name:18s} {rows:>6,} rows")
    con.close()


if __name__ == "__main__":
    main()
