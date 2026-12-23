-- Cancellations as a share of gross sales, month by month.
WITH s AS (
    SELECT date_trunc('month', invoice_date)::DATE AS month,
           SUM(CASE WHEN is_cancellation THEN 0 ELSE quantity * price END) AS gross_revenue,
           SUM(CASE WHEN is_cancellation THEN -quantity * price ELSE 0 END) AS cancelled_value
    FROM lines
    GROUP BY 1
)
SELECT month,
       ROUND(gross_revenue, 2)                                   AS gross_revenue,
       ROUND(cancelled_value, 2)                                 AS cancelled_value,
       ROUND(100.0 * cancelled_value / NULLIF(gross_revenue, 0), 2) AS cancellation_pct
FROM s
ORDER BY month;
