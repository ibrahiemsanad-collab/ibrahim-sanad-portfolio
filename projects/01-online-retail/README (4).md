# Online Retail II — monthly revenue, period comparisons and country mix

*A self-directed practice project on a public dataset. I built it to practise the work a data analyst does in a commercial team: clean a messy transaction file, answer a revenue question in SQL, check the answer in Excel, and put the result on a dashboard someone could act on. There is no employer or client behind it, and the recommendations are mine, not decisions anyone took.*

*مشروع تدريبي على داتاسيت عام. بنيته لأتمرن على شغل المحلل البياني في فريق تجاري: تنظيف ملف معاملات ملخبط، والإجابة على سؤال إيراد بالـSQL، والمراجعة في إكسل، والداشبورد. مفيش صاحب عمل ولا عميل وراه، والتوصيات رأيي أنا، مش قرارات حد خدها.*

---

## الشرح بالعربي

### 1. في فقرة واحدة

المشروع ده بياخد ملف معاملات كامل لمتجر هدايا أونلاين في بريطانيا: 1,067,371 سطر على سنتين.

اللي طلع إن الإيراد موسمي ومش بينمو. بيطلع من سبتمبر لنوفمبر في السنتين، ونوفمبر أعلى شهر في الداتا كلها.

ولما قارنت السنة بالسنة على نفس المدة، 2011 طلعت أقل من 2010 بـ0.8%. وكمان 85.2% من الإيراد جاي من بلد واحدة.

### 2. السؤال

القرار اللي ورا المشروع: الشركة بتخطط شغل السنة على متوسط شهري ثابت. هل ده صح؟

هل الإيراد بيزيد أصلًا؟ وأنهي أسواق هي اللي شايلة البيزنس؟

### 3. الداتا

Online Retail II من UCI Machine Learning Repository: كل فاتورة لمتجر هدايا أونلاين مسجل في بريطانيا، من 1 ديسمبر 2009 لـ9 ديسمبر 2011.

1,067,371 سطر في شيتين، ورخصة CC BY 4.0. الأعمدة: رقم الفاتورة، كود الصنف، الوصف، الكمية، تاريخ الفاتورة، سعر الوحدة، كود العميل، البلد.

- الإلغاءات متسجلة كفواتير عادية بأرقام بادئة بحرف C، ومش مفصولة عن البيع: 19,494 سطر.
- أسطر بكمية صفر أو أقل: تسويات مخزون وشطب.
- أسطر بسعر صفر: هدايا وتالف.
- 15.4% من إيراد البيع مش عليه كود عميل، وده 236,121 سطر، فمينفعش ينسب لعميل.
- ديسمبر 2011 فيه 9 أيام بس، ومينفعش يتقارن بشهر كامل.

### 4. اللي عملته

1. نزّلت الملف من UCI وضمّيت الشيتين في جدول واحد.
2. شلت فواتير الإلغاء: 19,494 سطر.
3. شلت الأسطر اللي كميتها صفر أو أقل، والأسطر اللي سعرها صفر.
4. سبت الأسطر اللي من غير كود عميل في جدول البيع وعلّمت عليها، وشلتها من أي حساب على مستوى العميل.
5. حمّلت الناتج في DuckDB: 1,041,670 سطر بيع صافي.
6. كتبت خمس كويريز: إيراد شهري مع التغيير عن الشهر اللي قبله، توزيع البلاد، مؤشرات عامة، مقارنة سنة بسنة على نفس المدة، ونسبة الإلغاء.
7. بنيت نفس الملخص في إكسل بمعادلات حية، وراجعته.
8. طلعت الشارتات والداشبورد من نفس الناتج.

### 5. اللي طلع

1. **نوفمبر أعلى شهر في السنتين: £1,509,496 في 2011، بزيادة 30.7% عن أكتوبر.** الشغل بيتركز في آخر الخريف، مش موزع على السنة.
2. **من سبتمبر لنوفمبر الإيراد بيطلع +59% في 2010 و+43% في 2011.** نفس المنحنى بيتكرر في السنتين، يعني ده موسم مش صدفة.
3. **المقارنة العادلة من 1 يناير لـ9 ديسمبر: £9,919,059 في 2010 مقابل £9,842,956 في 2011، يعني 0.8% أقل من 2010.** مفيش نمو. اللي بيتغير هو شكل السنة مش حجمها.
4. **المملكة المتحدة 85.21% من الإيراد، وأعلى خمس بلاد 94.8%.** البيزنس معتمد على سوق واحدة، وأي هزة فيها بتبان في الرقم كله.
5. **سوق التصدير مش سوق: أيرلندا فيها 5 عملاء بـ£664,432، يعني £132,886 للعميل، مقابل £3,340 للعميل في بريطانيا.** الخمسة دول حسابات wholesale، فالتعامل معاهم إدارة حسابات مش تسويق.
6. **الإلغاءات 7.33% من إجمالي قيمة المبيعات، وبتقفز لـ19.0% في يناير 2011 و32.11% في ديسمبر 2011.** الإلغاء بيتكدس بعد الموسم، ولازم يتابع كمؤشر لوحده.
7. **أعلى 10 عملاء = 15.9% من الإيراد، وأعلى 100 = 37.5%.** خسارة عميل wholesale واحد في أيرلندا بتكلف أكتر من خسارة حوالي أربعين عميل تجزئة في بريطانيا.

### 6. الحدود

- متجر واحد، سنتين، بالجنيه الإسترليني. مفيش تعميم على بيزنس تاني من غير ما يتشغل عليه من جديد.
- 15.4% من إيراد البيع مش منسوب لعميل، فالتركيز محسوب على 84.6% المعروفة بس.
- ديسمبر 2011 تسع أيام، فمستبعد من مقارنة السنة بالسنة، ومكتوب جنبه فين ما يظهر.
- أكواد الأصناف فيها حاجات مش منتجات، زي الشحن والخصومات والتسويات. محسوبة لأنها جزء من الإيراد، بس مش منتجات.
- مفيش بيانات تكلفة، فالتحليل إيراد وميكس، مش ربحية.

### 7. الخطوة الجاية

- التخطيط على منحنى الموسم مش على متوسط شهري: المخزون والعمالة والحملات تتبع سبتمبر ونوفمبر.
- التعامل مع التصدير كإدارة حسابات بأسماء، مش كتسويق.
- خط شهري للإلغاءات يبقى مؤشر لوحده، بدل ما يتخبى جوه صافي الإيراد.

---

## The explanation in English

### 1. In one paragraph

This project takes the whole transaction file of a UK online giftware retailer: 1,067,371 lines over two years.

The revenue turned out to be seasonal, not growing. It climbs from September to a November peak in both years, and November is the biggest month in the data.

Compared like for like, 2011 came in 0.8% below 2010. And 85.2% of the revenue comes from one country.

### 2. The question

The decision behind it: the business plans the year on a flat monthly average. Is that right?

Is the revenue growing at all, and which markets carry it?

### 3. The data

Online Retail II, UCI Machine Learning Repository: every invoice of a UK-registered online giftware retailer, 1 December 2009 to 9 December 2011.

1,067,371 lines across two sheets, CC BY 4.0. Columns: invoice, stock code, description, quantity, invoice date, unit price, customer ID, country.

- Cancellations sit in the same file as ordinary invoices, marked only by an invoice number starting with C: 19,494 lines.
- Lines with a quantity of zero or below: stock adjustments and write-offs.
- Lines with a price of zero: giveaways and damages.
- 15.4% of sale revenue has no customer ID attached, 236,121 lines, so it cannot be attributed to anyone.
- December 2011 holds nine days only, so it cannot be compared with a full month.

### 4. What I did

1. Downloaded the file from UCI and stacked the two sheets into one table.
2. Dropped the cancellation invoices: 19,494 lines.
3. Dropped lines with a quantity of zero or below, and lines with a price of zero.
4. Kept the lines with no customer ID in the sales table, flagged them, and left them out of anything customer-level.
5. Loaded the result into DuckDB: 1,041,670 clean sale lines.
6. Wrote five queries: monthly revenue with the change on the previous month, country share, headline KPIs, a like-for-like year-on-year comparison, and cancellation rate by month.
7. Rebuilt the same summary in Excel with live formulas, and checked it.
8. Rendered the charts and the dashboard from the same query outputs.

### 5. What it found

1. **November is the peak in both years: £1,509,496 in 2011, up 30.7% on October.** The work concentrates in late autumn instead of spreading across the year.
2. **September to November lifts revenue by 59% in 2010 and 43% in 2011.** The same curve repeats in both years, so it is a season, not a fluke.
3. **Like for like, 1 January to 9 December: £9,919,059 in 2010 against £9,842,956 in 2011, which is −0.8%.** There is no growth. What changes is the shape of the year, not its size.
4. **The UK is 85.21% of revenue and the top five countries are 94.8%.** The business rests on one market, so a shock there shows in the whole number.
5. **The export book is not a market: five customers in Ireland carry £664,432, about £132,886 each, against £3,340 per UK customer.** Those five are wholesale accounts, so the work is account management, not marketing.
6. **Cancellations are 7.33% of gross sales value, spiking to 19.0% in January 2011 and 32.11% in December 2011.** Cancellations pile up after the peak, so they deserve their own monthly line.
7. **The top 10 customers hold 15.9% of revenue and the top 100 hold 37.5%.** Losing one Irish wholesale account costs more than losing about forty UK retail customers.

### 6. What it does not tell you

- One retailer, two years, GBP. Nothing here generalises to another business without re-running it.
- 15.4% of sale revenue has no customer, so concentration is measured on the identified 84.6% only.
- December 2011 covers nine days, so it is excluded from the year-on-year comparison and flagged wherever it appears.
- Stock codes include non-products such as postage, discounts and adjustments. They stay because they are part of revenue, but they are not products.
- No cost data, so this is revenue and mix, not profitability.

### 7. What I would do next

- Plan to the season, not to a monthly average: stock, staffing and campaign spend follow the September to November ramp.
- Run the export book as named account management rather than marketing.
- Track cancellations monthly as their own measure instead of burying them in net revenue.

---

## How to reproduce it

```bash
# 1. download the file from UCI into data/ (online_retail_II.xlsx)
python3 python/build_dataset.py        # clean + load into DuckDB (data/retail.duckdb)
python3 python/run_queries.py          # run every sql/*.sql, write outputs/*.csv
python3 python/make_charts.py          # charts/ and dashboard/dashboard.png
python3 python/build_excel.py          # excel/retail_revenue_analysis.xlsx
python3 python/export_for_powerbi.py   # outputs/sales_flat.csv, for the Power BI model
```

`python/build_dataset.py` reads the Excel file once, about 75 seconds; everything after that queries the DuckDB database.

## The dashboard

![Dashboard](dashboard/dashboard.png)

One page: five KPI cards, revenue by month for both years, the top countries, and the last eight months with the change against the previous month. `dashboard/POWERBI.md` lists every measure and visual so the same page can be rebuilt in Power BI; the image was rendered from the same query outputs with Python, so the numbers on it are the numbers in `outputs/`.

## Files

```
sql/        01_monthly_revenue · 02_country_share · 03_kpis · 04_yoy_like_for_like · 05_cancellation_rate
python/     build_dataset.py · run_queries.py · make_charts.py · build_excel.py · export_for_powerbi.py
excel/      retail_revenue_analysis.xlsx  (formulas over a daily extract: SUMIFS, RANK, INDEX/MATCH)
charts/     01_monthly_revenue · 02_monthly_change · 03_country_share · 04_revenue_per_customer
dashboard/  dashboard.png · POWERBI.md
outputs/    one CSV per query, as run
data/       README.md with where to download the source file
```

## Tools

DuckDB for SQL (window functions: `LAG`, `RANK`, running totals), pandas and matplotlib for Python, openpyxl for the workbook, Power BI for the dashboard spec.
