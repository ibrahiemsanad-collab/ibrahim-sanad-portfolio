"""Export the flat tables Power BI would import.

supplier_spend_flat.csv   one row per purchase order line (complete orders only)
vendor_products.csv       the approved supplier list per part, with price and lead time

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
        COPY (SELECT po_id, line_id, order_date::DATE AS order_date, order_month, order_quarter,
                     vendor_id, vendor, preferred, credit_rating, product_id, product,
                     part_family, category, order_qty, unit_price, line_total,
                     received_qty, rejected_qty, ship_days, promised_days, slack_days
              FROM po_lines WHERE status = 4 ORDER BY order_date, po_id, line_id)
        TO '{OUT / "supplier_spend_flat.csv"}' (HEADER, DELIMITER ',')
    """)
    con.execute(f"""
        COPY (SELECT pv.product_id, p.product, pv.vendor_id, v.vendor, v.preferred,
                     pv.lead_time_days, pv.last_receipt_cost, pv.min_order_qty, pv.max_order_qty
              FROM product_vendor pv
              JOIN product p USING (product_id)
              JOIN vendor v USING (vendor_id)
              ORDER BY p.product, pv.last_receipt_cost)
        TO '{OUT / "vendor_products.csv"}' (HEADER, DELIMITER ',')
    """)
    for name in ("supplier_spend_flat.csv", "vendor_products.csv"):
        rows = con.execute(f"SELECT COUNT(*) FROM read_csv_auto('{OUT / name}')").fetchone()[0]
        print(f"{name:26s} {rows:>6,} rows")
    con.close()


if __name__ == "__main__":
    main()
