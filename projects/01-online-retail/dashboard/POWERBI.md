# Rebuilding the dashboard in Power BI

Power BI Desktop runs on Windows only, so the `.pbix` is not in this repository. This is the build sheet: follow it and the page matches `dashboard/dashboard.png`, which was produced from the same query outputs.

Time: about 30–40 minutes.

## 1. Load the data

Get a flat sales table out of DuckDB first:

```bash
python3 python/export_for_powerbi.py   # writes outputs/sales_flat.csv, 1,041,670 rows
```

Then load that CSV into Power BI (Get Data > Text/CSV) and name the table `sales`.

Also export a calendar table, or create one in Power BI with `CALENDAR(DATE(2009,12,1), DATE(2011,12,9))`.

## 2. Model

- `sales` (fact), `Dates` (date dimension), `Country` optional.
- Relationship: `sales[sale_date]` → `Dates[Date]`, one to many, single direction.
- Mark `Dates` as a date table.

## 3. Measures

```DAX
Revenue = SUMX ( sales, sales[quantity] * sales[price] )

Invoices = DISTINCTCOUNT ( sales[invoice] )

Customers = DISTINCTCOUNT ( sales[customer_id] )

Avg Invoice Value = DIVIDE ( [Revenue], [Invoices] )

Revenue PM = CALCULATE ( [Revenue], DATEADD ( Dates[Date], -1, MONTH ) )

Change vs PM = DIVIDE ( [Revenue] - [Revenue PM], [Revenue PM] )

Revenue LY = CALCULATE ( [Revenue], SAMEPERIODLASTYEAR ( Dates[Date] ) )

UK Share =
DIVIDE (
    CALCULATE ( [Revenue], sales[country] = "United Kingdom" ),
    [Revenue]
)
```

## 4. Page layout

| Visual | Type | Fields |
| --- | --- | --- |
| Revenue | Card | `[Revenue]` |
| Invoices | Card | `[Invoices]` |
| Customers | Card | `[Customers]` |
| Avg invoice | Card | `[Avg Invoice Value]` |
| UK share | Card | `[UK Share]` |
| Revenue by month | Line chart | Axis `Dates[Month]`, Values `[Revenue]` and `[Revenue LY]` |
| Top countries | Clustered bar | Axis `sales[country]`, Values `[Revenue]`, Top N filter = 8 |
| Month table | Table | `Dates[Month]`, `[Revenue]`, `[Invoices]`, `[Customers]`, `[Change vs PM]` |

Slicers: `Dates[Year]`, `sales[country]`. Put a card visual for the note *"December 2011 covers 1–9 December only"* so the partial month is never read as a fall.

## 5. Formatting

- Currency format `£#,##0` for revenue, `0.0%` for percentages.
- Line chart: 2010 in grey, 2011 in teal, legend at top left, Y axis starting at zero.
- Bar chart: sort by revenue descending, data labels on.
- Table: conditional formatting on `[Change vs PM]` (red below zero).
- Title the page *"Online Retail II — revenue performance"* and put the source line in a text box at the bottom: *UCI Machine Learning Repository, CC BY 4.0*.

## 6. What to screenshot for the portfolio

1. The full page at 1600px wide.
2. The month table with the November peak visible.
3. A tooltip or drill-through on one country, to show the page is interactive.
