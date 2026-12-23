"""Build the cleaned dataset for the Online Retail II revenue analysis.

Reads the two sheets of the UCI file, applies the cleaning rules written in the
README, and writes a DuckDB database plus small CSV extracts.

Run: python3 python/build_dataset.py
"""
import duckdb
import pandas as pd

RAW = "data/online_retail_II.xlsx"
DB = "data/retail.duckdb"


def main() -> None:
    sheets = pd.read_excel(RAW, sheet_name=None, engine="openpyxl")
    frames = []
    for name, frame in sheets.items():
        frame = frame.copy()
        frame["source_sheet"] = name
        frames.append(frame)
    raw = pd.concat(frames, ignore_index=True)

    raw = raw.rename(
        columns={
            "Invoice": "invoice",
            "StockCode": "stock_code",
            "Description": "description",
            "Quantity": "quantity",
            "InvoiceDate": "invoice_date",
            "Price": "price",
            "Customer ID": "customer_id",
            "Country": "country",
        }
    )
    raw["invoice"] = raw["invoice"].astype(str)
    raw["stock_code"] = raw["stock_code"].astype(str)
    raw["customer_id"] = raw["customer_id"].astype("Int64")
    raw["revenue"] = raw["quantity"] * raw["price"]
    raw["is_cancellation"] = raw["invoice"].str.upper().str.startswith("C")

    # Cleaning rules, applied once and recorded here so the numbers are reproducible.
    raw["is_sale"] = (
        (~raw["is_cancellation"])
        & (raw["quantity"] > 0)
        & (raw["price"] > 0)
    )
    raw["has_customer"] = raw["customer_id"].notna()

    lines = raw[
        [
            "invoice",
            "stock_code",
            "description",
            "quantity",
            "invoice_date",
            "price",
            "customer_id",
            "country",
            "revenue",
            "is_cancellation",
            "is_sale",
            "has_customer",
            "source_sheet",
        ]
    ]

    con = duckdb.connect(DB)
    con.execute("DROP TABLE IF EXISTS lines")
    con.execute("CREATE TABLE lines AS SELECT * FROM lines")
    con.execute(
        """
        CREATE OR REPLACE VIEW sales AS
        SELECT *
        FROM lines
        WHERE is_sale
          AND price > 0
          AND quantity > 0
        """
    )
    con.execute(
        """
        CREATE OR REPLACE VIEW cancellations AS
        SELECT *
        FROM lines
        WHERE is_cancellation
        """
    )
    con.close()

    print(f"rows loaded: {len(lines):,}")
    print(f"sale lines: {int(lines['is_sale'].sum()):,}")
    print(f"cancellation lines: {int(lines['is_cancellation'].sum()):,}")
    print(
        "date range:",
        lines["invoice_date"].min().date(),
        "to",
        lines["invoice_date"].max().date(),
    )


if __name__ == "__main__":
    main()
