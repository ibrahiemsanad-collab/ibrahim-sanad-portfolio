# Data

**There is no dataset to download for this project.** The register is generated, because a real
document register belongs to the project it serves and cannot be published. What is published is
the generator: `python/build_dataset.py`, seed 2417, in the folder above.

## What it generates

| File in `data/raw/` | What it holds | Rows |
| --- | --- | --- |
| `register_export.csv` | one row per document: number, title, discipline, type, originator, planned issue, the revision the register calls current, and its status | 606 |
| `revision_log.csv` | one row per revision: issue date, purpose, review due date, review received date, outcome, reviewer, comment count | 1,140 |
| `transmittal_log.csv` | one row per cover sheet: date, from, to, purpose, method, acknowledgement date | 614 |
| `transmittal_lines.csv` | one row per document on a cover sheet: transmittal, document, revision sent | 1,151 |

`python/build_dataset.py` then cleans all four and writes `data/document_control.duckdb` with the
tables `docs`, `revs`, `trans`, `lines`, plus the views `revisions_clean`, `review_events`,
`transmittal_lines` and `register_check`. Both the raw files and the database are gitignored: the
generator rebuilds them, and the seed is fixed, so the numbers come back identical.

## The rules it follows

- **Project:** 2417, a twelve-month fit-out package in 10th of Ramadan City, 27 January 2025 to
  30 January 2026. Four parties: client, consultant, main contractor, two subcontractors.
- **Disciplines:** architecture (26% of documents), structural (20%), mechanical and electrical
  (24%), fire (12%), civil (18%).
- **Document types:** drawings, shop drawings, specifications, method statements, inspection and
  test plans, material submissions, reports, each with its own review allowance (7 to 21 days).
- **Revision chain:** a revision closes the document when it comes back approved or approved with
  comments; a rejection or a revise-and-resubmit starts the next revision, after a rework delay.
  Documents close at six revisions at most.
- **Routing:** 70% of revisions go to the consultant for approval, 12% to the client for
  information, 18% to a subcontractor for construction.
- **Transmittals:** one cover sheet per recipient per day, carrying the current revision of each
  document issued that day, with a method and an acknowledgement.

## The six things wrong with the export, on purpose

A clean register would teach nothing, so the generator damages the export the way a real one is
damaged:

1. **Dates in three formats** in the same column: `12/03/2025`, `2025-03-12`, `12 Mar 2025`.
2. **Six duplicate document numbers**: register rows carrying a number that already belongs to
   another document, with no revision history behind them.
3. **Eleven revisions missing from the log**, so a chain reads `A` then `C` while the transmittal
   proves the missing revision went out.
4. **Nine revision dates running backwards**, of which seven actually break the order once parsed.
5. **Thirty-four transmittal lines carrying a replaced revision**, so a copy leaves the office with
   a drawing that is already superseded. Forty lines end up stale in total.
6. **Fourteen documents where the register's current revision disagrees with the log**, plus 34
   revisions with no reviewer recorded and reviewer initials written four different ways.

`README.md` in the folder above shows what each one looked like, why it matters, and what the
cleaning did about it.
