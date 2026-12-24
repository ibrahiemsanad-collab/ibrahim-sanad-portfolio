-- For every product bought from more than one approved supplier: the price spread
-- across those suppliers, what was actually paid, and the premium over the cheapest.
-- Price basis is LastReceiptCost, which is the price the purchase orders are billed at
-- (StandardPrice is a master list price that never appears on an order line).
WITH approved AS (
    SELECT product_id,
           COUNT(*)                    AS approved_vendors,
           MIN(last_receipt_cost)      AS cheapest,
           MAX(last_receipt_cost)      AS dearest,
           MIN(lead_time_days)         AS fastest_lead_days,
           MAX(lead_time_days)         AS slowest_lead_days
    FROM product_vendor
    GROUP BY 1
), bought AS (
    SELECT product_id,
           ANY_VALUE(product)          AS product,
           ANY_VALUE(category)         AS category,
           SUM(line_total)             AS spend,
           SUM(order_qty)              AS units,
           SUM(line_total) / NULLIF(SUM(order_qty), 0) AS avg_paid,
           COUNT(DISTINCT vendor_id)   AS vendors_used
    FROM po_lines
    WHERE status = 4
    GROUP BY 1
)
SELECT b.product_id,
       b.product,
       b.category,
       a.approved_vendors,
       b.vendors_used,
       ROUND(a.cheapest, 2)                                  AS cheapest_price,
       ROUND(a.dearest, 2)                                   AS dearest_price,
       ROUND(100.0 * (a.dearest - a.cheapest) / NULLIF(a.cheapest, 0), 1) AS spread_pct,
       ROUND(b.avg_paid, 2)                                  AS avg_price_paid,
       ROUND(100.0 * (b.avg_paid - a.cheapest) / NULLIF(a.cheapest, 0), 1) AS premium_vs_cheapest_pct,
       ROUND(b.spend, 2)                                     AS spend,
       ROUND((b.avg_paid - a.cheapest) * b.units, 2)         AS gap_to_cheapest,
       a.fastest_lead_days,
       a.slowest_lead_days
FROM bought b
JOIN approved a USING (product_id)
ORDER BY gap_to_cheapest DESC;
