# Power BI build sheet

The dashboard image in this folder was rendered from the query outputs with Python, so the numbers
on it are the numbers in `outputs/`. To rebuild the same page in Power BI Desktop, import the four
tables below and use these measures and visuals.

## Tables to import

| Table | Source | Grain |
| --- | --- | --- |
| `Documents` | `outputs/documents_flat.csv` | one row per document (600) |
| `Revisions` | `outputs/revisions_flat.csv` | one row per revision (1,140) |
| `Transmittals` | `outputs/transmittals_flat.csv` | one row per cover sheet (614) |
| `Lines` | `outputs/lines_flat.csv` | one row per document on a cover sheet (1,151) |

`python/export_for_powerbi.py` writes the four flat files from the DuckDB tables.

Relationships: `Revisions[doc_number]` many-to-one `Documents[doc_number]`;
`Lines[doc_number]` many-to-one `Documents[doc_number]`; `Lines[transmittal_no]` many-to-one
`Transmittals[transmittal_no]`. The stale flag already sits on `Lines`, computed against the
transmittal's own date, so do not recompute it in DAX against the document's latest revision.

## Measures

```DAX
Documents = COUNTROWS ( Documents )

Revisions = COUNTROWS ( Revisions )

Reviews closed = CALCULATE ( [Revisions], NOT ISBLANK ( Revisions[review_received] ) )

Late reviews = CALCULATE ( [Revisions], Revisions[days_late] > 0 )

Late review share = DIVIDE ( [Late reviews], [Reviews closed] )

Late review days = SUMX ( FILTER ( Revisions, Revisions[days_late] > 0 ), Revisions[days_late] )

Average days late = DIVIDE ( [Late review days], [Late reviews] )

Median turnaround =
MEDIANX ( FILTER ( Revisions, NOT ISBLANK ( Revisions[review_received] ) ), Revisions[turnaround_days] )

Transmittals = COUNTROWS ( Transmittals )

Stale lines = CALCULATE ( COUNTROWS ( Lines ), Lines[superseded] = TRUE )

Stale transmittals =
CALCULATE ( DISTINCTCOUNT ( Lines[transmittal_no] ), Lines[superseded] = TRUE )

Stale share = DIVIDE ( [Stale lines], COUNTROWS ( Lines ) )

Register drift = CALCULATE ( COUNTROWS ( Documents ), Documents[register_drift] = TRUE )

Acknowledged = CALCULATE ( [Transmittals], NOT ISBLANK ( Transmittals[acknowledged] ) )

Average days to acknowledge =
AVERAGEX ( FILTER ( Transmittals, NOT ISBLANK ( Transmittals[acknowledged] ) ), Transmittals[ack_days] )
```

## Visuals

1. **Five cards:** Documents, Revisions, Transmittals, Late review share, Stale transmittals share.
2. **Bar chart, reviews late by discipline:** `Documents[discipline]` on the axis, `[Late review
   share]` as the value, sorted descending, with `[Late review days]` in the tooltip.
3. **Column chart, revisions per document:** `Documents[revision_count]` (1 to 6) on the axis,
   `[Documents]` as the value, and a line for the cumulative share of `[Late review days]`.
4. **Column chart, stale transmittals by month:** `Transmittals[month]` on the axis, `[Stale
   transmittals]` as the value with `[Transmittals]` behind it in a lighter colour.
5. **Table, the ten documents that took the most review time:** `doc_number`, `title`,
   `discipline`, revision count, rejections, `[Late review days]`, status at the cut-off.

## Notes

- The review allowance differs by document type (7 to 21 days), so never compare turnaround against
  one number: compare `days_late`, which is already measured against the right allowance.
- `superseded` is fixed at the transmittal date, not against today's register. A revision that was
  current when it went out is not stale, however old it is now.
