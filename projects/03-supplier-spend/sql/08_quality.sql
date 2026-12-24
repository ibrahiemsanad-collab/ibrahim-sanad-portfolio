-- Data quality and delivery facts that limit what can be claimed.
SELECT COUNT(*)                                                      AS lines,
       ROUND(100.0 * SUM(received_qty) / SUM(order_qty), 2)          AS received_pct,
       ROUND(100.0 * SUM(rejected_qty) / SUM(order_qty), 2)          AS rejected_pct,
       COUNT(DISTINCT ship_days)                                     AS distinct_ship_days,
       MIN(ship_days)                                                AS min_ship_days,
       MAX(ship_days)                                                AS max_ship_days,
       COUNT(DISTINCT promised_days)                                 AS distinct_promised_days,
       MIN(promised_days)                                            AS min_promised_days,
       MAX(promised_days)                                            AS max_promised_days,
       SUM(CASE WHEN ship_days > promised_days THEN 1 ELSE 0 END)    AS lines_late
FROM po_lines
WHERE status = 4;
