"""Export a flat sales table for Power BI (or any other BI tool).

Run: python3 python/export_for_powerbi.py
Writes outputs/sales_flat.csv — about 1.04 million rows, ~70 MB, not committed.
"""
from pathlib import Path

import duckdb

DB = "data/retail.duckdb"
OUT = Path("outputs/sales_flat.csv")


def main() -> None:
    OUT.parent.mkdir(exist_ok=True)
    con = duckdb.connect(DB, read_only=True)
    con.execute(
        f"""
        COPY (
            SELECT invoice,
                   CAST(invoice_date AS DATE) AS sale_date,
                   stock_code,
                   description,
                   quantity,
                   price,
                   ROUND(quantity * price, 2) AS revenue,
                   customer_id,
                   country
            FROM sales
        ) TO '{OUT}' (HEADER, DELIMITER ',')
        """
    )
    rows = con.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
    con.close()
    print(f"wrote {OUT} ({rows:,} rows, {OUT.stat().st_size / 1e6:.0f} MB)")


if __name__ == "__main__":
    main()
