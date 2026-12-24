# Ibrahim Sanad · محلل بيانات · Data Analyst

I take a messy transaction file and turn it into a dashboard someone can act on. Every project here runs end to end: the cleaning, the SQL, the check in Excel, the dashboard.

The page ([`index.html`](index.html)) is bilingual: Arabic first and right-to-left, with an English version behind a switch at the top. One static file, no build step, no external requests, and the choice is remembered in the browser.

This repository is the portfolio. Each folder is one finished piece of work on a real, public dataset. No client data and no invented numbers: every figure in a write-up is produced by the code in the same folder, and the CSV it came from is committed beside it.

---

## The projects

| # | Project | Question | Tools | Headline |
| --- | --- | --- | --- | --- |
| 01 | [Online retail revenue](projects/01-online-retail/) | How did revenue move month by month, and which markets carry the business? | SQL, Python, Excel, Power BI | Seasonal, not growing: November peaks in both years, like-for-like revenue −0.8%, UK 85.2% of revenue |
| 02 | [AdventureWorks sales rep quota attainment](projects/02-sales-quota/) | Who is hitting quota, and what separates the reps who do? | SQL, Python, Excel, Power BI | The shortfall is seasonal, not one rep: 106.7% in autumn quarters, 60.2% in spring, 82.6% team attainment |
| 03 | [AdventureWorks supplier spend and concentration](projects/03-supplier-spend/) | Who carries the spend, how dependent is the business on one supplier, and what would a buyer do differently? | SQL, Python, Excel, Power BI | No supplier dominates (largest 7.2%, 24 suppliers to 80%), but 59 single-sourced parts carry 21.7% of spend, and brakes are $4.10M from one vendor |

---

### 01 · Online retail: where the revenue actually comes from

[`projects/01-online-retail`](projects/01-online-retail/)

**In one paragraph.** A UK online giftware retailer's whole transaction file, 1,067,371 lines over two years, asked one question: how does the revenue move? It moves with the season and not with growth. November is the peak in both years, the like-for-like year came in 0.8% below the year before, and 85.2% of the revenue comes from one country.

**The question.** The business plans the year on a flat monthly average. Is that right, is the revenue growing at all, and which markets carry it?

**The data.** [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) from UCI, CC BY 4.0: every invoice of a UK-registered online giftware retailer, 1 December 2009 to 9 December 2011, 1,067,371 lines across two sheets. What was wrong with it: cancellations recorded as ordinary invoices (19,494 lines), zero and negative quantities, zero prices, 15.4% of sale revenue with no customer ID, and a last month holding nine days.

**What I did.**

1. Cleaned the extract: dropped the cancellations, the zero and negative quantities and the zero prices, and kept the anonymous lines flagged. That leaves 1,041,670 sale lines.
2. Loaded it into DuckDB.
3. Wrote five queries: monthly revenue with the change on the previous month, country share, headline KPIs, a like-for-like year-on-year comparison, and cancellation rate by month.
4. Rebuilt the summary in Excel with live formulas and checked it.
5. Rendered the charts and the dashboard from the same query outputs.

**What it found.**

1. **November is the peak in both years:** £1,509,496 in 2011, up 30.7% on October. The work concentrates in late autumn.
2. **September to November lifts revenue 59% in 2010 and 43% in 2011.** The curve repeats, so it is a season and not a fluke.
3. **Like for like, 2011 is 0.8% below 2010:** £9,919,059 against £9,842,956. There is no growth.
4. **The UK is 85.21% of revenue and the top five countries 94.8%.** One market carries the business.
5. **Five customers in Ireland carry £664,432, about £132,886 each, against £3,340 per UK customer.** The export book is account management, not marketing.
6. **Cancellations are 7.33% of gross sales value,** 19.0% in January 2011 and 32.11% in December 2011. They pile up after the peak.
7. **The top 10 customers hold 15.9% of revenue.** Losing one Irish wholesale account costs more than losing about forty UK retail customers.

**What it does not tell you.** One retailer, two years, GBP, and no cost data. Customer concentration is measured on the 84.6% of revenue that carries a customer ID, and the last month is nine days.

**What I would do next.** Plan to the season instead of a monthly average, manage the export book as named accounts, and track cancellations as their own monthly line.

### 02 · AdventureWorks: sales rep performance and quota attainment

[`projects/02-sales-quota`](projects/02-sales-quota/)

**In one paragraph.** Microsoft's AdventureWorks sales database, measured rep by rep against the quota each one was given. The team runs at 82.6% of quota and only 31.5% of rep-quarters reach it. The shortfall is not a person: the same 17 reps run at 106.7% in autumn quarters and 60.2% in spring ones, while the quota stays flat all year.

**The question.** A sales manager wants to know whether the problem is a few people, the way quotas are set, or the shape of the year. Who needs help, and who has been handed a quota that is not fair?

**The data.** AdventureWorks OLTP, Microsoft's sample database, through the CSV export at [olafusimichael/AdventureWorksCSV](https://github.com/olafusimichael/AdventureWorksCSV) (MIT): 31,465 orders and 121,317 lines, 31 May 2011 to 1 May 2014, USD. What was wrong with it: most orders carry no salesperson at all (3,806 of the 31,465 do), quota dates are jittered quarter ends rather than calendar quarters, quotas were revised mid-period and some were cut to a few thousand dollars, and the late joiners have only 3 to 7 covered quarters.

**What I did.**

1. Downloaded the CSVs and loaded them into DuckDB.
2. Joined orders to salesperson, quota history, territory history, customer and product.
3. Decided a sale is an order with a salesperson attached: 3,806 orders, $80,487,704.18 of the $109,846,381.40 total.
4. Took revenue as order SubTotal with tax and freight out, and checked it against the sum of LineTotal.
5. Defined each quota period from that rep's own quota dates and dropped the first one, which has no known start: 146 rep-quarters across 17 reps and 635 customers.
6. Measured attainment per rep-quarter, then grouped the same rep-quarters by the quarter of the year they end in.
7. Reported medians rather than means, because the revised quotas distort the average.
8. Rendered the charts and the dashboard from the same query outputs.

**What it found.**

1. **The team runs at 82.6% of quota:** $72.30M against $87.59M. The whole team is short, not one rep.
2. **46 of 146 rep-quarters (31.5%) reach quota,** and the median rep-quarter is 87.2%. Most reps miss most of the time.
3. **Autumn quarters run at 106.7% with 26 at quota, spring quarters at 60.2% with one.** The miss is seasonal, and the flat quota is what makes three quarters of the year look short.
4. **Revenue per rep runs from $172,524 to $10,367,007, a sixty-fold spread.** The size of the book varies enormously.
5. **Attainment stays between 74% and 94% despite that spread,** because each quota is set against the rep's own book. Attainment alone hides the difference.
6. **The highest attainment, 207%, belongs to a $73,000 quota against $151,257 of revenue.** The smallest book produces the biggest percentage.
7. **The top three reps carry 36.9% of revenue and bikes are 82.4% of what reps sell.** The number rests on a handful of names and one product line.

**What it does not tell you.** One fictional company, three years, USD, and no cost or margin data. $8,185,030 of rep revenue falls outside quota coverage and is in the revenue totals but not the attainment panel. Orders after the last quota date cannot be measured against a quota.

**What I would do next.** Set the quota per quarter on the shape of the season, judge reps on revenue and attainment together, and put the top three reps and the bikes category on a risk list.

### 03 · AdventureWorks: supplier spend, concentration and price

[`projects/03-supplier-spend`](projects/03-supplier-spend/)

**In one paragraph.** The purchasing side of Microsoft's AdventureWorks sample database, asked who actually carries the spend and how much of the business rests on one supplier. No supplier dominates: the largest is 7.2% of spend and it takes 24 suppliers to reach 80%. The dependency is at the part level instead: 59 parts have a single approved supplier and carry $12.35M, 21.7% of spend, with brakes alone at $4.10M from one vendor.

**The question.** A buyer wants to know who they actually depend on, and what to do about it next week. Three follow-ups made it worth doing: is the concentration at the supplier level or the part level, is the business paying more than it needs to for the same part, and can suppliers be compared on delivery at all.

**The data.** AdventureWorks OLTP, Microsoft's sample database, through the 2019 CSV export at [olafusimichael/AdventureWorksCSV](https://github.com/olafusimichael/AdventureWorksCSV) (MIT): 4,012 purchase orders and 8,845 lines, 16 April 2011 to 19 July 2014, USD, a fictional bicycle manufacturer so the suppliers are component vendors. What was wrong with it: 323 orders are pending, approved or rejected rather than spent, the product master leaves 182 of the 211 parts uncategorised, there is no receipt date (only a ship date), and there are no contracts, rebates, cost history or capacity data.

**What I did.**

1. Downloaded the CSVs and loaded them into DuckDB.
2. Decided what counts as spend: complete purchase orders only (Status = 4), which leaves 3,689 of 4,012 orders and 8,169 of 8,845 lines, $56.82M of $63.79M.
3. Took spend as the line total with tax and freight out, and checked it against the header SubTotal: the same number.
4. Used LastReceiptCost rather than StandardPrice, because every line is billed at the receipt cost and no line sits at the master price.
5. Derived 11 part families from the product name, because the master leaves 182 parts uncategorised and a category analysis would have covered 14% of spend.
6. Measured concentration twice, at the supplier level (Pareto, Herfindahl) and at the part level (approved suppliers per part).
7. Compared the price paid with the cheapest approved price for the same part, across the 152 parts with more than one approved supplier.
8. Measured delivery from order date to ship date against the promised date, and found nothing to measure.
9. Rendered the charts and the dashboard from the same query outputs.

**What it found.**

1. **The largest supplier, Superior Bicycles, is 7.2% of spend ($4,100,308).** The top three carry 17.4%, the top five 25.5%, the top ten 43.7%, and it takes 24 suppliers to reach 80%. The Herfindahl index is 3.0 on a 0 to 10,000 scale.
2. **The dependency is per part: 59 parts have one approved supplier and carry $12,346,956, 21.7% of spend.** That number is invisible in any supplier-level measure, which is the point of measuring it per part.
3. **Brakes are two parts, one supplier, $4,100,308, 7.2% of all spend.** The clearest single-source exposure in the data.
4. **62.6% of order lines were billed at the cheapest approved price.** The average spread between the cheapest and dearest approved supplier for the same part is 8.3%, and the widest is 47.4% on the Touring Rim, $26.60 against $39.20.
5. **Moving every line to the cheapest approved price would have saved $813,896, 1.83%** of the $44.47M spent on multi-source parts, and 64.9% of that saving is in five parts. The Touring Rim alone is $311,850. Real, but second-order next to the single-source exposure.
6. **Delivery cannot be compared.** All 8,169 lines shipped in exactly 9 days against a 14 day promise, 0% late, 99.05% of ordered quantity received and 1.18% rejected, while the vendor master claims lead times of 15 to 19 days. No variation means no supplier can be ranked on speed or reliability from this data.
7. **Pedals are 21.5% of spend, tires and tubes 20.6%, wheels and rims 16.5%,** and 36.3% of spend sits on parts the master does not categorise at all.

**What it does not tell you.** One fictional company, three years, USD, and a purchasing database that behaves suspiciously regularly (constant 9 day shipping, prices fixed per vendor). Lateness cannot be measured: there is no receipt date and shipping is a constant. No contracts or rebates, so the price gap is a list-price gap. Quality is one field. The part families are derived from product names. The price gap assumes the cheapest supplier could absorb the volume. And it is spend, not profitability: there is no cost or margin data.

**What I would do next.** Qualify a second source for the 59 single-sourced parts, starting with brakes. Re-baseline the vendor master lead times. Then work the price gap in order of size, starting with the five parts that hold two-thirds of it.

---

## How to read a project

1. **README first.** One paragraph, the question, the data, the steps, the findings with their numbers, the limits, and what comes next. Arabic first, then English, in the same seven parts for every project.
2. **Then `sql/`.** One file per question, readable on its own. Run them against the DuckDB file the build script creates.
3. **Then `outputs/`.** One CSV per query, exactly as it ran. Every number in the write-up is in one of them.
4. **Then `dashboard/`.** The image, plus a build sheet listing every measure and visual so the page can be rebuilt in Power BI.

## What I work in

- **SQL.** DuckDB and PostgreSQL. Window functions (`LAG`, `RANK`, running totals), CTEs, cohort and period comparisons.
- **Python.** pandas for cleaning, matplotlib for charts and the dashboard render, openpyxl for the Excel workbook.
- **Excel.** SUMIFS, INDEX/MATCH, RANK, pivot tables, a summary sheet that recalculates from a daily extract.
- **Power BI.** Star-schema model, date table, DAX measures, one-page layout.

## Repository layout

```
.
├── index.html                  the portfolio page (GitHub Pages serves this)
├── README.md                   this file
└── projects/
    ├── 01-online-retail/
    │   ├── README.md           the seven-part write-up, Arabic and English
    │   ├── sql/                5 query files
    │   ├── python/             build_dataset, run_queries, make_charts, build_excel
    │   ├── excel/              retail_revenue_analysis.xlsx
    │   ├── charts/             4 charts as PNG
    │   ├── dashboard/          dashboard.png and POWERBI.md (build sheet)
    │   ├── outputs/            one CSV per query, as run
    │   └── data/               where the source file goes (not committed)
    ├── 02-sales-quota/
    │   ├── README.md           the seven-part write-up, Arabic and English
    │   ├── sql/                8 query files
    │   ├── python/             build_dataset, run_queries, make_charts, build_excel
    │   ├── excel/              rep_performance.xlsx
    │   ├── charts/             4 charts as PNG
    │   ├── dashboard/          dashboard.png and POWERBI.md (build sheet)
    │   ├── outputs/            8 CSVs, one per query
    │   └── data/               where the source files go (not committed)
    └── 03-supplier-spend/
        ├── README.md           the seven-part write-up, Arabic and English
        ├── sql/                8 query files
        ├── python/             build_dataset, run_queries, make_charts, build_excel, export_for_powerbi
        ├── excel/              supplier_spend.xlsx
        ├── charts/             4 charts as PNG
        ├── dashboard/          dashboard.png and POWERBI.md (build sheet)
        ├── outputs/            8 CSVs, one per query
        ├── data/               where the source files go (not committed)
        └── requirements.txt
```

## Reproducing a project

Each project folder has its own `requirements.txt` and a "How to reproduce it" block in its README. Nothing here needs a paid tool: the SQL runs on DuckDB, the Python is standard pandas and matplotlib, and the Power BI file is replaced by a build sheet plus the rendered image because Power BI Desktop is Windows only.

## Data and licences

All datasets are public and free to download. Project 01 uses Online Retail II from the UCI Machine Learning Repository under CC BY 4.0. Projects 02 and 03 use AdventureWorks OLTP, Microsoft's sample database, under the MIT licence: project 02 the sales side, project 03 the purchasing side. The source files are not committed; project 01's `data/README.md` says where to get it.

<!-- CONTACT: add your email and LinkedIn URL here once you want them public.
     Example:
     **Get in touch:** [email](mailto:you@example.com) · [LinkedIn](https://www.linkedin.com/in/your-handle)
-->
