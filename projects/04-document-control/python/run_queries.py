"""Run every sql/*.sql against the DuckDB database and write one CSV per query."""
from __future__ import annotations

import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "document_control.duckdb"
SQL = ROOT / "sql"
OUT = ROOT / "outputs"


def main() -> None:
    OUT.mkdir(exist_ok=True)
    con = duckdb.connect(str(DB), read_only=True)
    for path in sorted(SQL.glob("*.sql")):
        df = con.execute(path.read_text()).df()
        target = OUT / f"{path.stem}.csv"
        df.to_csv(target, index=False)
        print(f"{path.name:30s} {len(df):>5,} rows -> {target.name}")
        if df.empty:
            print("  !! empty result", file=sys.stderr)
    con.close()


if __name__ == "__main__":
    main()
