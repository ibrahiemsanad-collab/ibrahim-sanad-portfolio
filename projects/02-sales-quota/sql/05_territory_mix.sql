-- Revenue by territory with the reps and customers behind it.
SELECT territory,
       COUNT(DISTINCT rep_id)                    AS reps,
       COUNT(DISTINCT customer_id)               AS customers,
       COUNT(*)                                  AS orders,
       ROUND(SUM(subtotal), 2)                   AS revenue,
       ROUND(AVG(subtotal), 2)                   AS avg_order,
       ROUND(100.0 * SUM(subtotal) / SUM(SUM(subtotal)) OVER (), 2) AS share_pct
FROM sales
GROUP BY 1
ORDER BY revenue DESC;
