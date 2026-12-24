# Power BI build sheet

The dashboard image in this folder was rendered from the query outputs with Python, so the
numbers on it are the numbers in `outputs/`. To rebuild the same page in Power BI Desktop,
import the two tables below and use these measures and visuals.

## Tables to import

| Table | Source | Grain |
| --- | --- | --- |
| `Lines` | `outputs/supplier_spend_flat.csv` | one row per purchase order line, complete orders only (8,169) |
| `VendorProducts` | `outputs/vendor_products.csv` | one row per approved product–vendor pair (460) |

Relationships: `Lines[product_id]` many-to-one `VendorProducts[product_id]` is **not** safe —
one part has several approved vendors, so it fans out and inflates spend. Either relate on a
bridge table built from `DISTINCT product_id`, or compute the price measures in DAX over
`VendorProducts` filtered by product, as below.

## Measures

```DAX
Spend = SUM ( Lines[line_total] )

Orders = DISTINCTCOUNT ( Lines[po_id] )

Suppliers = DISTINCTCOUNT ( Lines[vendor_id] )

Parts = DISTINCTCOUNT ( Lines[product_id] )

Top supplier share =
VAR top = TOPN ( 1, VALUES ( Lines[vendor], [Spend] ), [Spend], DESC )
RETURN DIVIDE ( CALCULATE ( [Spend], top ), [Spend] )

Top 5 share =
VAR ranked = ADDCOLUMNS ( VALUES ( Lines[vendor] ), "@spend", [Spend] )
RETURN DIVIDE ( SUMX ( TOPN ( 5, ranked, [@spend], DESC ), [@spend] ), [Spend] )

Cumulative share (by supplier) =
VAR thisSpend = [Spend]
RETURN DIVIDE (
    SUMX ( FILTER ( ALLSELECTED ( Lines[vendor] ), [Spend] >= thisSpend ), [Spend] ),
    CALCULATE ( [Spend], ALLSELECTED ( Lines[vendor] ) )
)

Suppliers to reach 80% =
VAR ranked = ADDCOLUMNS ( VALUES ( Lines[vendor] ), "@spend", [Spend],
                          "@cum", CALCULATE ( [Cumulative share (by supplier)] ) )
RETURN COUNTROWS ( FILTER ( ranked, [@cum] < 0.8 ) ) + 1

Approved suppliers per part = COUNTROWS ( RELATEDTABLE ( VendorProducts ) )

Cheapest approved price =
CALCULATE ( MIN ( VendorProducts[last_receipt_cost] ),
            FILTER ( ALL ( VendorProducts ), VendorProducts[product_id] = MAX ( Lines[product_id] ) ) )

Dearest approved price =
CALCULATE ( MAX ( VendorProducts[last_receipt_cost] ),
            FILTER ( ALL ( VendorProducts ), VendorProducts[product_id] = MAX ( Lines[product_id] ) ) )

Single-sourced spend =
SUMX ( FILTER ( VALUES ( Lines[product_id] ), [Approved suppliers per part] = 1 ), [Spend] )

Single-sourced share = DIVIDE ( [Single-sourced spend], [Spend] )

Price gap to cheapest =
SUMX ( VALUES ( Lines[product_id] ),
       VAR units = SUM ( Lines[order_qty] )
       VAR paid = DIVIDE ( [Spend], units )
       RETURN IF ( [Approved suppliers per part] > 1, ( paid - [Cheapest approved price] ) * units ) )

Rejected share = DIVIDE ( SUM ( Lines[rejected_qty] ), SUM ( Lines[order_qty] ) )
```

## Visuals, top to bottom

1. **Five KPI cards** on a sand background: `Spend`, `Suppliers`, `Suppliers to reach 80%`,
   `Top 5 share`, `Single-sourced share`.
2. **Takeaway line** (text box, teal, bold) under the subtitle: the one sentence a buyer should read.
3. **Pareto, left:** a column chart of `Spend` by `Lines[vendor]` (top 15, sorted descending) on
   the same axis as a line chart of `Cumulative share (by supplier)`, with a constant line at 80%.
4. **Price gap, right:** horizontal bars of `Price gap to cheapest` by product, top 10, sorted.
5. **Table, bottom:** `Lines[vendor]` with `Spend`, share, cumulative share, `Orders`, parts,
   average `VendorProducts[lead_time_days]`, and `Rejected share` — top 8 suppliers.

## Formatting

Canvas 16:10, teal `#2F7F74` for bars and the takeaway line, sand `#F6F2EF` for card backgrounds,
ink `#251F21` for text. Number formats: currency with no decimals, percentages to one decimal.
Test the page at phone width (single-column layout, cards stacked) before publishing: the image in
this folder is the phone-readable version.

## Why there is no .pbix here

Power BI Desktop is Windows-only and was not available, so the page ships as a rendered PNG plus
this build sheet. Everything on the image comes from `outputs/*.csv`, so the rebuild should match.
