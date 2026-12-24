-- Headline numbers for the dashboard.
WITH base AS (
    SELECT COUNT(DISTINCT po_id)      AS orders,
           COUNT(*)                   AS lines,
           COUNT(DISTINCT vendor_id)  AS suppliers,
           COUNT(DISTINCT product_id) AS products,
           SUM(line_total)            AS spend
    FROM po_lines
    WHERE status = 4
), conc AS (
    SELECT * FROM read_csv_auto('outputs/02_concentration.csv')
), gap AS (
    SELECT SUM(gap_to_cheapest) AS price_gap,
           SUM(spend)           AS spend_in_scope
    FROM read_csv_auto('outputs/03_price_spread.csv')
    WHERE approved_vendors > 1
), single AS (
    SELECT SUM(spend) AS single_source_spend
    FROM read_csv_auto('outputs/06_single_source.csv')
    WHERE approved_vendors = 1
)
SELECT base.orders,
       base.lines,
       base.suppliers,
       base.products,
       ROUND(base.spend, 2)                              AS spend,
       conc.suppliers_to_80pct,
       conc.top1_pct,
       conc.top5_pct,
       conc.hhi,
       ROUND(gap.price_gap, 2)                           AS price_gap,
       ROUND(100.0 * gap.price_gap / gap.spend_in_scope, 2) AS price_gap_pct,
       ROUND(single.single_source_spend, 2)              AS single_source_spend,
       ROUND(100.0 * single.single_source_spend / base.spend, 1) AS single_source_pct
FROM base, conc, gap, single;
