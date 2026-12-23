"""Run every query in sql/ against the DuckDB database and export the results.

Each .sql file is executed as-is, so the SQL in the repository is the SQL that
produced the CSVs and the charts.

Run: python3 python/run_queries.py
"""
from pathlib import Path

import duckdb
import pandas as pd

DB = "data/retail.duckdb"
SQL_DIR = Path("sql")
OUT_DIR = Path("outputs")


def main() -> None:
    OUT_DIR.mkdir(exist_ok=True)
    con = duckdb.connect(DB, read_only=True)
    for path in sorted(SQL_DIR.glob("*.sql")):
        sql = path.read_text(encoding="utf-8")
        frame = con.execute(sql).df()
        out = OUT_DIR / f"{path.stem}.csv"
        frame.to_csv(out, index=False)
        print(f"\n=== {path.name} -> {out} ({len(frame)} rows)")
        with pd.option_context("display.width", 200, "display.max_columns", 20):
            print(frame.head(30).to_string(index=False))
    con.close()


if __name__ == "__main__":
    main()
