-- Lead time per supplier: what the vendor master promises, what the orders actually
-- took, and how much slack there was against the promised date.
WITH master AS (
    SELECT vendor_id,
           COUNT(*)                AS approved_products,
           AVG(lead_time_days)     AS master_lead_days,
           MIN(lead_time_days)     AS min_lead_days,
           MAX(lead_time_days)     AS max_lead_days
    FROM product_vendor
    GROUP BY 1
), actual AS (
    SELECT vendor_id,
           COUNT(*)              AS lines,
           AVG(ship_days)        AS actual_ship_days,
           AVG(promised_days)    AS promised_days,
           AVG(slack_days)       AS avg_slack_days,
           AVG(CASE WHEN ship_days > promised_days THEN 1 ELSE 0 END) AS late_share
    FROM po_lines
    WHERE status = 4
    GROUP BY 1
)
SELECT v.vendor_id,
       v.vendor,
       v.orders,
       v.products,
       ROUND(v.spend, 2)                       AS spend,
       ROUND(m.master_lead_days, 1)            AS master_lead_days,
       m.min_lead_days,
       m.max_lead_days,
       ROUND(a.actual_ship_days, 1)            AS actual_ship_days,
       ROUND(a.promised_days, 1)               AS promised_days,
       ROUND(a.avg_slack_days, 1)              AS avg_slack_days,
       ROUND(100.0 * a.late_share, 1)          AS late_pct
FROM vendor_spend v
JOIN actual a ON a.vendor_id = v.vendor_id
LEFT JOIN master m ON m.vendor_id = v.vendor_id
ORDER BY v.spend DESC;
