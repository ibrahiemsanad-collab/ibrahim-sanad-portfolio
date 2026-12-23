-- Monthly revenue, with the month before it beside it.
-- Window function instead of a self-join: one pass over the data.
WITH monthly AS (
    SELECT date_trunc('month', invoice_date)::DATE AS month,
           SUM(quantity * price)                  AS revenue,
           COUNT(DISTINCT invoice)                AS invoices,
           COUNT(DISTINCT customer_id)            AS active_customers,
           SUM(quantity)                          AS units
    FROM sales
    GROUP BY 1
)
SELECT month,
       revenue,
       invoices,
       active_customers,
       units,
       LAG(revenue) OVER (ORDER BY month)                        AS prev_month,
       revenue - LAG(revenue) OVER (ORDER BY month)               AS diff,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
             / NULLIF(LAG(revenue) OVER (ORDER BY month), 0), 1)  AS change_pct
FROM monthly
ORDER BY month;
