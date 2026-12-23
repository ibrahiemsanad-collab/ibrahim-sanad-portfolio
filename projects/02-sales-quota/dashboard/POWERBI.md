# Power BI build sheet

The dashboard image in this folder was rendered from the query outputs with Python, so the
numbers on it are the numbers in `outputs/`. To rebuild the same page in Power BI Desktop,
load the two tables below and use these measures and visuals.

## Tables to import

| Table | Source | Grain |
| --- | --- | --- |
| `Sales` | `outputs/sales_flat.csv` | one row per reseller order |
| `RepQuarters` | `outputs/rep_quarters.csv` | one row per rep per quota period |

Relationships: `Sales[rep_id]` many-to-one `RepQuarters[rep_id]`. Mark `RepQuarters[period_end]`
as a date column; if you add a calendar table, relate it to `Sales[order_date]`.

## Measures

```DAX
Revenue = SUM ( Sales[subtotal] )

Orders = COUNTROWS ( Sales )

Reps = DISTINCTCOUNT ( Sales[rep_id] )

Customers = DISTINCTCOUNT ( Sales[customer_id] )

Avg order = DIVIDE ( [Revenue], [Orders] )

Quota = SUM ( RepQuarters[quota] )

Revenue in quota periods = SUM ( RepQuarters[revenue] )

Team attainment = DIVIDE ( [Revenue in quota periods], [Quota] )

Rep-quarters at quota =
COUNTROWS ( FILTER ( RepQuarters, RepQuarters[revenue] >= RepQuarters[quota] ) )

Hit rate = DIVIDE ( [Rep-quarters at quota], COUNTROWS ( RepQuarters ) )

Attainment % = DIVIDE ( SUM ( RepQuarters[revenue] ), SUM ( RepQuarters[quota] ) )
```

## Visuals, matching the image

1. **KPI cards, top row**: Revenue, Reps, Orders, Team attainment, Hit rate.
2. **Revenue by rep**: horizontal bar chart, `Sales[rep_name]` on the axis, `[Revenue]` as the value,
   sorted descending, top three bars in the accent colour.
3. **Revenue against quota by quarter**: clustered column chart with `RepQuarters[period_end]` on the
   axis and `[Revenue in quota periods]` next to `[Quota]`; add a line for `[Attainment %]` on a
   secondary axis with a constant line at 100%.
4. **Top reps table**: rep name, territory, revenue, share of revenue, average order, attainment,
   quarters at quota.
5. **Slicers**: `Sales[territory]` and `Sales[order_date]` (year-quarter).

## Colour and type

Background white, accent `#2F7F74`, secondary bars `#E3DEDB`, text `#251F21`, secondary text
`#6B6366`, warning line `#C0564F`. Numbers right-aligned, percentages to one decimal.
