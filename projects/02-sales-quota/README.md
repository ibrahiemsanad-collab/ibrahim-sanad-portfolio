# AdventureWorks — sales rep performance and quota attainment

*A self-directed practice project on a public dataset. I built it to practise the work a sales analyst does: take a transactional sales database, decide what a sale means and whose it is, measure each rep against the quota they were given, and put the answer on one page a sales manager could act on. There is no employer or client behind it, and the recommendations are mine, not decisions anyone took.*

*مشروع تدريبي على داتاسيت عام. بنيته لأتمرن على شغل محلل المبيعات: تاخد قاعدة مبيعات، وتقرر إيه هو البيع وبيتبع مين، وتقيس كل مندوب على الكوتة اللي اتحددت له، وتطلع النتيجة في صفحة واحدة مدير مبيعات يقدر يتحرك عليها. مفيش صاحب عمل ولا عميل وراه، والتوصيات رأيي أنا، مش قرارات حد خدها.*

---

## الشرح بالعربي

### 1. في فقرة واحدة

المشروع ده بياخد قاعدة مبيعات AdventureWorks، الشركة الوهمية اللي مايكروسوفت بتنشرها كداتا تجريبية، ويحسب كل مندوب مبيعات على الكوتة اللي اتحددت له.

الفريق كله بيحقق 82.6% من الكوتة، و31.5% بس من أرباع المندوبين وصلت.

اللي طلع إن المشكلة مش في مندوب واحد: نفس الـ17 مندوب بيعملوا 106.7% في أرباع الخريف و60.2% في أرباع الربيع، والكوتة ثابتة على كل الأرباع.

### 2. السؤال

القرار اللي ورا المشروع: مدير مبيعات عايز يعرف هل المشكلة في ناس معينة، ولا في طريقة وضع الكوتة، ولا في شكل السنة.

مين محتاج تدخل، ومين ماخد كوتة مش عادلة؟

### 3. الداتا

AdventureWorks OLTP، قاعدة مايكروسوفت التجريبية، عن طريق تصدير CSV من olafusimichael/AdventureWorksCSV برخصة MIT.

31,465 أوردر و121,317 سطر، من 31 مايو 2011 لـ1 مايو 2014، بالدولار. ربطت الأوردرات بالمندوب، وتاريخ الكوتة، والتيريتوري وتاريخه، والعميل، والصنف.

- أغلب الأوردرات مش عليها مندوب: 3,806 أوردر بس من 31,465 هي اللي عليها مندوب، والباقي أوردرات أونلاين مينفعش تنسب لحد.
- تواريخ الكوتة أرباع مش مضبوطة، زي 2012-05-30 و2014-03-01، فمينفعش تفترض إنها أرباع تقويم.
- الكوتة اتعدلت أثناء الفترة، وبعضها اتصغر لآلاف قليلة، فالنسبة بتطلع رقم ملهوش معنى، وربع واحد طلع 9,800%.
- بعض المندوبين تاريخ كوتتهم قصير: 7 مندوبين عندهم من 3 لـ7 أرباع بس.

### 4. اللي عملته

1. نزّلت الـCSV من الريبو المذكور وحمّلتها في DuckDB.
2. ربطت الجداول: هيدر الأوردر وسطوره، المندوب، تاريخ الكوتة، التيريتوري وتاريخه، العميل والمتجر، الموظف، وتصنيف المنتج.
3. قررت إن البيع هو الأوردر اللي عليه مندوب: 3,806 أوردر بإيراد $80,487,704.18 من $109,846,381.40 إجمالي.
4. حسبت الإيراد على SubTotal من غير ضرائب وشحن، وراجعته على مجموع LineTotal وطلع نفس الرقم.
5. عرّفت فترة الكوتة من تواريخ كوتة المندوب نفسه، من 80 لـ100 يوم، وشلت أول فترة لأنها بتبدأ من غير بداية معروفة: 146 ربع مندوب لـ17 مندوب.
6. خدت التيريتوري من تاريخ التيريتوري في يوم الأوردر، لأن مندوبين غيّروا تيريتوري في النص.
7. حسبت التحقيق لكل ربع مندوب، وبعدين جمعت نفس الأرباع بالموسم اللي بتنتهي فيه.
8. استخدمت الوسيط مش المتوسط في النسب، لأن الكوتة المعدلة بتلخبط المتوسط.
9. طلعت الشارتات والداشبورد من نفس الناتج.

### 5. اللي طلع

1. **الفريق بيحقق 82.6% من الكوتة: $72.30M مقابل $87.59M كوتة.** الفريق كله قصير، مش مندوب واحد.
2. **46 من 146 ربع مندوب، يعني 31.5%، وصلوا الكوتة، ووسيط الربع 87.2%.** أغلب المندوبين بيقصروا في أغلب الأوقات.
3. **أرباع الخريف 106.7% و26 ربع وصل الكوتة، وأرباع الربيع 60.2% وربع واحد بس وصل.** المشكلة موسمية، والكوتة الثابتة هي اللي بتخلي تلات أرباع من السنة ناقصة.
4. **إيراد المندوب من $172,524 بتاع Syed Abbas بـ16 أوردر، لـ$10,367,007 بتاع Linda Mitchell بـ418 أوردر، فرق 60 مرة.** فرق حجم الكتاب بين مندوب ومندوب ضخم.
5. **التحقيق كله بين 74% و94% رغم فرق الستين مرة، لأن كل كوتة متحسبة على كتاب صاحبها.** التحقيق لوحده بيخفي الفرق، فلازم يتقري مع الإيراد.
6. **أعلى تحقيق في الجدول 207% لمندوب كوتته $73,000 وإيراده $151,257.** أصغر كتاب بيطلع أعلى نسبة، فالترتيب بالنسبة لوحده بيظلم الكبار.
7. **أعلى 3 مندوبين = 36.9% من الإيراد، وأعلى 5 = 56.4%.** الإيراد معتمد على كام اسم.
8. **الدراجات 82.4% من اللي بيتبيع.** لو خط دراجات واحد اتحرك، الرقم كله بيتحرك معاه.

### 6. الحدود

- شركة وهمية واحدة، تلات سنين، بالدولار. مفيش تعميم من غير ما يتشغل تاني.
- $8,185,030 من إيراد المندوبين بره تغطية الكوتة: قبل أول كوتة، أو بعد آخر واحدة، أو في الفراغ اللي بينهم. محسوبة في الإيراد، مش في التحقيق.
- تاريخ الكوتة ناقص للمندوبين الجدد: 7 مندوبين عندهم من 3 لـ7 أرباع مقابل 11 للمخضرمين.
- الكوتة المعدلة بتطلع نسب ربع واحدة ملهاش معنى، عشان كده التقارير بتستخدم الوسيط.
- الإيراد SubTotal. مفيش تكلفة ولا هامش، فده تحقيق إيراد مش ربحية.
- أوردرات من 1 مارس 2014 لـ1 مايو 2014 ملهاش كوتة تتقاس عليها، فمستبعدة من التحقيق.

### 7. الخطوة الجاية

- الكوتة تتحط لكل ربع على حدة، على منحنى الموسم، بدل ما السنة تتقسم على 4.
- تقييم المندوب بالإيراد والتحقيق مع بعض، مش بواحد منهم.
- أعلى 3 مندوبين وخط الدراجات يتحطوا في قائمة متابعة مخاطر.

---

## The explanation in English

### 1. In one paragraph

This project takes the AdventureWorks sales database, Microsoft's fictional sample company, and measures every sales rep against the quota they were given.

The team runs at 82.6% of quota and only 31.5% of rep-quarters reach it.

The shortfall is not one person: the same 17 reps run at 106.7% in autumn quarters and 60.2% in spring ones, while the quota stays flat across the year.

### 2. The question

The decision behind it: a sales manager wants to know whether the problem is a few people, the way quotas are set, or the shape of the year.

Who needs help, and who has been handed a quota that is not fair?

### 3. The data

AdventureWorks OLTP, Microsoft's sample database, through the CSV export at olafusimichael/AdventureWorksCSV (MIT licence).

31,465 orders and 121,317 lines, 31 May 2011 to 1 May 2014, USD. Orders joined to the rep, quota history, territory history, customer and product.

- Most orders carry no salesperson: 3,806 of the 31,465 have one, and the rest are online orders that cannot be attributed to anyone.
- Quota dates are jittered quarter ends, such as 2012-05-30 and 2014-03-01, not calendar quarters.
- Quotas were revised during the period, some down to a few thousand dollars, which produces meaningless single-period percentages. One rep-quarter shows 9,800%.
- Quota history is short for the reps who joined late: 7 reps have 3 to 7 covered quarters.

### 4. What I did

1. Downloaded the CSVs from that repository and loaded them into DuckDB.
2. Joined order header and lines to salesperson, quota history, territory and territory history, customer and store, employee, and product hierarchy.
3. Decided a sale is an order with a salesperson attached: 3,806 orders, $80,487,704.18 of the $109,846,381.40 total.
4. Took revenue as order SubTotal with tax and freight out, and checked it against the sum of LineTotal: the same number.
5. Defined each quota period from that rep's own quota dates, 80 to 100 days, and dropped the first period because it has no known start: 146 rep-quarters across 17 reps.
6. Took territory from territory history on the order date, because reps move territory mid-window.
7. Measured attainment per rep-quarter, then grouped the same rep-quarters by the quarter of the year they end in.
8. Reported medians rather than means, because revised quotas distort the average.
9. Rendered the charts and the dashboard from the same query outputs.

### 5. What it found

1. **The team runs at 82.6% of quota: $72.30M against $87.59M.** The whole team is short, not one rep.
2. **46 of 146 rep-quarters, 31.5%, reach quota, and the median rep-quarter is 87.2%.** Most reps miss most of the time.
3. **Autumn quarters run at 106.7% with 26 at quota, spring quarters at 60.2% with one.** The miss is seasonal, and a flat quota is what makes three quarters of the year look short.
4. **Revenue per rep runs from $172,524 for Syed Abbas on 16 orders to $10,367,007 for Linda Mitchell on 418 orders, a sixty-fold spread.** The size of the book varies enormously between reps.
5. **Attainment stays between 74% and 94% despite that spread, because each quota is set against the rep's own book.** Attainment alone hides the difference, so it has to be read next to revenue.
6. **The highest attainment in the panel, 207%, belongs to a rep with a $73,000 quota and $151,257 of revenue.** The smallest book produces the biggest percentage, so ranking on attainment alone punishes the large books.
7. **The top three reps carry 36.9% of revenue and the top five 56.4%.** The revenue rests on a handful of names.
8. **Bikes are 82.4% of what the reps sell.** If one bike line moves, the whole number moves with it.

### 6. What it does not tell you

- One fictional company, three years, USD. Nothing here generalises without re-running it.
- $8,185,030 of rep revenue falls outside quota coverage: before a rep's first quota row, after the last one, or in the gaps between them. It is in the revenue totals and not in the attainment panel.
- Quota history is sparse for late joiners: 7 reps have 3 to 7 covered quarters against 11 for the long-serving ones.
- Revised quotas produce meaningless single-period percentages, which is why the panel reports medians.
- Revenue is order SubTotal. There is no cost or margin data, so this is revenue attainment, not profitability.
- Orders from 1 March 2014 to 1 May 2014 have no quota to measure against and are excluded from attainment.

### 7. What I would do next

- Set the quota per quarter on the shape of the season, not as the year divided by four.
- Judge reps on revenue and attainment together, never on one of them.
- Put the top three reps and the bikes category on a risk list.

---

## How to reproduce it

```bash
# 1. download the CSVs into data/csv/ (see data/README.md)
python3 python/build_dataset.py        # clean + load into DuckDB (data/adventureworks.duckdb)
python3 python/run_queries.py          # run every sql/*.sql, write outputs/*.csv
python3 python/make_charts.py          # charts/ and dashboard/dashboard.png
python3 python/build_excel.py          # excel/rep_performance.xlsx
python3 python/export_for_powerbi.py   # outputs/sales_flat.csv, for the Power BI model
```

## The dashboard

![Dashboard](dashboard/dashboard.png)

One page: five KPI cards, revenue by rep, revenue against quota by quarter with the attainment line, and the top eight reps with revenue, share, average order, attainment and quarters at quota. `dashboard/POWERBI.md` lists every measure and visual so the page can be rebuilt in Power BI; the image was rendered from the same query outputs with Python, so the numbers on it are the numbers in `outputs/`.

## Files

```
sql/        01_rep_performance · 02_quota_attainment · 03_rep_attainment_summary
            04_quarterly_attainment · 05_territory_mix · 06_product_mix · 07_kpis · 08_seasonality
python/     build_dataset.py · run_queries.py · make_charts.py · build_excel.py · export_for_powerbi.py
excel/      rep_performance.xlsx  (formulas over a 3,806-row order extract: SUMIFS, COUNTIFS, RANK, INDEX/MATCH)
charts/     01_rep_revenue · 02_attainment · 03_quarterly_attainment · 04_product_mix
dashboard/  dashboard.png · POWERBI.md
outputs/    one CSV per query, as run
data/       README.md with the download commands
```

## Tools

DuckDB for SQL (window functions, `FILTER`, `arg_max`, `string_agg`, `MEDIAN`), pandas and matplotlib for Python, openpyxl for the workbook, LibreOffice to recalculate and check it, Power BI for the dashboard spec.
