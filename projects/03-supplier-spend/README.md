# AdventureWorks — supplier spend, concentration and price

**A self-directed practice project on a public dataset.** I built it to practise the work a
procurement analyst does: take a purchasing database, decide what counts as spend, find out who
actually carries the volume, test how much of the business depends on one supplier, and turn that
into a recommendation a buyer could act on. There is no employer or client behind it, and the
recommendation at the end is mine, not a decision anyone took.

## The question

> Who carries the spend, how dependent is the business on a single supplier, and what would a buyer
> do differently on Monday morning?

Three follow-ups made it worth doing: is the concentration at the supplier level or at the part
level, is the business paying more than it needs to for the same part, and can delivery performance
be compared across suppliers at all.

## The data

- **Dataset:** AdventureWorks OLTP, the Microsoft sample database — a fictional bicycle
  manufacturer and reseller, so the "suppliers" are component vendors (pedals, rims, brakes).
- **How I got it:** the 2019 CSV export at
  [olafusimichael/AdventureWorksCSV](https://github.com/olafusimichael/AdventureWorksCSV)
  (MIT licence), extracted from the
  [official Microsoft sample database](https://learn.microsoft.com/en-us/sql/samples/adventureworks-install-configure).
  `data/README.md` has the download commands.
- **Size:** 4,012 purchase orders and 8,845 order lines, 16 April 2011 to 19 July 2014, USD.
- **Tables joined:** purchase order header and detail, vendor, product–vendor (the approved
  supplier list per part, with price and lead time), product, subcategory, category, ship method.
- **What is not in it:** no contracts, no rebates, no negotiated terms, no quality returns beyond a
  rejected-quantity field, no unit-cost history, no supplier capacity. This is order-level spend.

## How I cleaned it

| Rule | Why | Effect |
| --- | --- | --- |
| Keep complete purchase orders only (`Status = 4`) | Status 1–3 are pending, approved and rejected orders: money committed or withdrawn, not spend that happened | 3,689 of 4,012 POs, 8,169 of 8,845 lines, $56.82M of $63.79M (89.1%) |
| Spend = line total (`OrderQty × UnitPrice`), tax and freight excluded | Tax is not spend with the supplier and freight is a separate cost | checked against header `SubTotal`: $56,820,056.53 both ways |
| Price basis is `LastReceiptCost`, not `StandardPrice` | Every one of the 8,169 lines is billed at exactly the vendor's `LastReceiptCost`; `StandardPrice` is a master list price that never appears on an order line | 0% of lines sit at `StandardPrice`, so price comparisons use the receipt cost |
| Part family derived from the product name | 182 of the 211 parts bought have no subcategory in the master, so category-level analysis would have covered only 14% of spend | 11 part families covering 100% of spend |
| Delivery measured from order date to ship date against the line's due date | The export has a promised date per line but no receipt date, so "on time" means shipped in time, not delivered in time | every line shipped in 9 days against a 14-day promise |

After cleaning: **79 suppliers, 211 parts, 8,169 lines, $56,820,056.53 of spend.**

## How to reproduce it

```bash
# 1. download the CSVs into data/csv/ (see data/README.md)
python3 python/build_dataset.py      # clean + load into DuckDB (data/adventureworks.duckdb)
python3 python/run_queries.py        # run every sql/*.sql, write outputs/*.csv
python3 python/make_charts.py        # charts/ and dashboard/dashboard.png
python3 python/build_excel.py        # excel/supplier_spend.xlsx
python3 python/export_for_powerbi.py # outputs/supplier_spend_flat.csv, for the Power BI model
```

## What I found

### 1. No supplier dominates — but the tail is long

![Pareto of suppliers](charts/01_pareto.png)

The largest supplier, Superior Bicycles, is **7.2% of spend ($4,100,307.75)**. The top three carry
17.4%, the top five 25.5%, the top ten 43.7%. The Herfindahl index is **3.0** on a 0–10,000 scale,
which is about as unconcentrated as a 79-supplier base gets. It takes **24 suppliers to reach 80%**
of spend.

That is the reassuring half of the answer, and it is also the misleading half: a portfolio can be
spread across many suppliers and still have a part that only one of them makes.

### 2. The dependency is per part: 22% of spend is single-sourced

Counting the approved suppliers for every part that was actually bought:

| Approved suppliers for the part | Parts | Spend | Share |
| --- | --- | --- | --- |
| One — no alternative | 59 | $12,346,956.01 | **21.7%** |
| Two | 109 | $40,908,350.75 | 72.0% |
| Three | 43 | $3,564,749.77 | 6.3% |

**$12.3M of spend sits on 59 parts with a single approved source**, and that number is invisible in
any supplier-level concentration measure — which is the point of measuring it per part. The sharpest
case is brakes: two parts (front and rear) worth **$4.10M, 7.2% of all spend, from one supplier**.
Pedals add $4.64M across three single-sourced parts. Raw metal is the opposite shape: 14 parts, only
$1.14M, but one supplier behind all of them.

### 3. Paying above the cheapest approved price costs about 1.8%

![Price gap against the cheapest approved supplier](charts/02_price_gap.png)

For the 152 parts with more than one approved supplier, comparing what was actually paid against the
cheapest approved price for the same part:

- **62.6% of order lines** were billed at the cheapest approved price; the rest were not.
- The average spread between the cheapest and dearest approved supplier for the same part is
  **8.3%**, and the widest is **47.4%** on the Touring Rim ($26.60 vs $39.20).
- Moving every line to the cheapest approved price would have saved **$813,896** — **1.83%** of the
  $44.47M spent on multi-source parts.
- That saving is not spread evenly: the **top five parts account for 64.9%** of it, and the Touring
  Rim alone for $311,850.

So price discipline is worth something, but it is a second-order lever next to the single-source
exposure.

### 4. Delivery performance cannot be compared, because there is nothing to compare

![Lead time](charts/03_lead_time.png)

Every one of the 8,169 lines was shipped exactly **9 days** after the order date, against a promise
of **14 days**: 0% late, average slack −5 days. Received quantity is 99.05% of ordered and 1.18% of
units were rejected.

The vendor master tells a different story: it carries lead times of **15 to 19 days** for the same
suppliers, and the correlation between a supplier's spend and their master lead time is only
**0.157**. Either every supplier performs identically and the master is wrong, or the ship date in
this export is a fixed rule rather than an observation. Either way, lead time is a constant here and
**no supplier can be ranked on speed or reliability from this data**. That is a data finding, not a
performance finding, and I have not dressed it up as one.

### 5. What the money buys

![Part family mix](charts/04_category_mix.png)

Pedals 21.5%, tires and tubes 20.6%, wheels and rims 16.5%, saddles and seat posts 15.1%,
drivetrain 13.7%, brakes 7.2%, then a long tail (raw metal 2.0%, paint and finish 1.7%, fasteners and
bearings 1.2%, grips 0.1%). By the master's own categories that is 43.1% components, 20.6%
accessories, and **36.3% on parts the master does not categorise at all** — which is why the part
families are derived.

## The recommendation

1. **Qualify a second source for the 59 single-sourced parts, starting with brakes.** That is $12.3M
   of spend with no fallback, and brakes alone are $4.10M from one supplier. A second approved vendor
   for two brake parts is the highest-value action on this page, and it does not require moving any
   volume — only having somewhere to move it.
2. **Re-baseline the vendor master lead times.** It says 15–19 days; every order in four years of
   history shipped in 9. Planning against a lead time that is 40–50% too long hides inventory it does
   not need to hold.
3. **Then work the price gap, in order of size.** Five parts carry two-thirds of the $813,896 gap and
   the Touring Rim carries 38% of it on its own. Steering volume on those five is a short, checkable
   list; a general "buy cheaper" instruction is not.

## The dashboard

![Dashboard](dashboard/dashboard.png)

One page: five KPI cards, the supplier Pareto with the cumulative line and the 80% mark, the largest
price gaps against the cheapest approved supplier, and the top eight suppliers with spend, share,
cumulative share, orders, parts, master lead time and rejected share. `dashboard/POWERBI.md` lists
every measure and visual so the page can be rebuilt in Power BI; the image was rendered from the same
query outputs with Python, so the numbers on it are the numbers in `outputs/`.

## Limitations

- One fictional company, three years, USD, and a purchasing database that behaves suspiciously
  regularly (constant 9-day shipping, prices that are fixed per vendor). Nothing here generalises
  without re-running it on real data.
- **Lead time and lateness cannot be measured**: there is no variation to measure, and there is no
  receipt date, only a ship date. On-time delivery, fill rate and reliability are out of reach here.
- **No contract or rebate data**, so the analysis cannot see volume discounts, payment terms or
  penalties — the price gap is a list-price gap, not a negotiated-cost gap.
- **Quality is one field** (`RejectedQty`). A supplier that ships everything late but is never
  rejected looks identical to a good one.
- **Part families are derived from product names**, because 182 of 211 parts have no master
  subcategory. The rules are in `python/build_dataset.py` and are deliberately simple; a real
  taxonomy would move a few million dollars between families.
- **`LastReceiptCost` is a master field, not an invoice.** It equals the price on every order line in
  this export, which makes the comparison clean but also means it cannot show price drift over time.
- The price gap assumes the cheapest approved supplier could absorb the volume. There is no capacity
  data to check that.
- The 323 purchase orders in status 1–3 ($6.97M) are excluded. Some of that money will become spend;
  it is not spend yet.

## Files

```
sql/        01_vendor_pareto · 02_concentration · 03_price_spread · 04_lead_time
            05_category_mix · 06_single_source · 07_kpis · 08_quality
python/     build_dataset.py · run_queries.py · make_charts.py · build_excel.py · export_for_powerbi.py
excel/      supplier_spend.xlsx  (live formulas over an 8,169-row line extract: SUMIFS, COUNTIFS, RANK, SUMPRODUCT)
charts/     01_pareto · 02_price_gap · 03_lead_time · 04_category_mix
dashboard/  dashboard.png · POWERBI.md
outputs/    one CSV per query, as run
data/       README.md with the download commands
```

## Tools

DuckDB for SQL (window functions, `FILTER`, `corr`, derived columns), pandas and matplotlib for
Python, openpyxl for the workbook, LibreOffice to recalculate and check it, Power BI for the
dashboard spec.

---

## خلاصة بالعربي

مشروع تدريبي على داتاسيت عام (AdventureWorks من مايكروسوفت)، الجزء الخاص بالمشتريات في شركة دراجات وهمية: **4,012 أمر شراء** من أبريل 2011 ليوليو 2014.

- حللت **3,689 أمر شراء مكتمل** بس (الحالة 4)، بإجمالي مشتريات **$56.82 مليون** من **79 مورد** و**211 قطعة**. أوامر الشراء غير المكتملة (الحالة 1–3، حوالي $6.97 مليون) مستبعدة لأنها فلوس ملتزم بها مش مصروف حصل.
- **مفيش مورد مسيطر**: أكبر مورد = **7.2%** بس من المشتريات، أعلى 3 موردين = 17.4%، ومحتاجين **24 مورد** نوصل بيهم لـ80% من الصرف. مؤشر Herfindahl = 3.0 من 10,000، يعني السوق مفتوح.
- **الخطورة مش في المورد، هي في القطعة**: **59 قطعة** ليها مورد واحد معتمد، وبتشيل **$12.35 مليون = 21.7%** من الصرف. أوضح مثال الفرامل: قطعتين بـ**$4.10 مليون** من مورد واحد.
- **فرق السعر**: 62.6% من بنود الأوردر اتشريت بأرخص سعر معتمد؛ متوسط الفرق بين أرخص وأغلى مورد معتمد لنفس القطعة **8.3%** (أقصاه 47.4% في الـTouring Rim). لو كل بند اتشري من الأرخص كان التوفير **$813,896 = 1.83%** من صرف القطع متعددة المصادر، و**64.9%** من التوفير ده في 5 قطع بس.
- **مفيش قياس لتأخير التوريد**: كل البنود اتشحنت في **9 أيام** بالظبط مقابل وعد بـ14 يوم، فمفيش أي اختلاف أقيسه بين الموردين. داتا المورد بتقول 15–19 يوم، وده غلط واضح.
- **التوصية**: اعتماد مورد تاني للـ59 قطعة أحادية المصدر (البداية بالفرامل)، وتصحيح الـlead time في ماستر الموردين، وبعد كده مطاردة فرق السعر في أكبر 5 قطع.

كل رقم في الصفحة دي طالع من كويري اتشغل فعلاً على الداتابيز، والشارتات والداشبورد والملف كله من نفس النتيجة.
