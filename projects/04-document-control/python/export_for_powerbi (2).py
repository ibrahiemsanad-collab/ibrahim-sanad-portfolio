"""Write the four flat tables Power BI imports, from the DuckDB database.

Run: python3 python/export_for_powerbi.py
"""
from __future__ import annotations

from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "document_control.duckdb"
OUT = ROOT / "outputs"


def main() -> None:
    OUT.mkdir(exist_ok=True)
    con = duckdb.connect(str(DB), read_only=True)

    con.execute(f"""
        COPY (
            SELECT d.doc_number, d.title, d.discipline, d.doc_type, d.originator,
                   d.planned_issue, d.register_rev, d.register_status,
                   d.logged_rev, d.logged_status, d.register_drift,
                   (SELECT COUNT(*) FROM revisions_clean r WHERE r.doc_number = d.doc_number)
                       AS revision_count,
                   (SELECT SUM(CASE WHEN r.days_late > 0 THEN r.days_late ELSE 0 END)
                      FROM revisions_clean r WHERE r.doc_number = d.doc_number) AS late_days
            FROM register_check d
        ) TO '{OUT / "documents_flat.csv"}' (HEADER, DELIMITER ',')
    """)

    con.execute(f"""
        COPY (
            SELECT doc_number, discipline, doc_type, originator, rev, rev_index, issue_date,
                   purpose, review_due, review_received, outcome, reviewer, comments,
                   days_late, turnaround_days
            FROM revisions_clean
        ) TO '{OUT / "revisions_flat.csv"}' (HEADER, DELIMITER ',')
    """)

    con.execute(f"""
        COPY (
            SELECT transmittal_no, date, to_org, purpose, method, acknowledged, ack_days,
                   doc_count, STRFTIME(date, '%Y-%m') AS month
            FROM trans
        ) TO '{OUT / "transmittals_flat.csv"}' (HEADER, DELIMITER ',')
    """)

    con.execute(f"""
        COPY (
            SELECT transmittal_no, doc_number, rev_sent, date, to_org, purpose,
                   latest_rev_at_date, superseded
            FROM transmittal_lines
        ) TO '{OUT / "lines_flat.csv"}' (HEADER, DELIMITER ',')
    """)

    for name in ("documents", "revisions", "transmittals", "lines"):
        n = con.execute(f"SELECT COUNT(*) FROM read_csv_auto('{OUT / (name + '_flat.csv')}')").fetchone()[0]
        print(f"{name}_flat.csv  {n:,} rows")
    con.close()


if __name__ == "__main__":
    main()
