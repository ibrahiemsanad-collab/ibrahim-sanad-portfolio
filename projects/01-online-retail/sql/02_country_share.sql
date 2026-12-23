-- Revenue by country, share of total, rank, and the running share (Pareto curve).
WITH country AS (
    SELECT country,
           SUM(quantity * price)          AS revenue,
           COUNT(DISTINCT invoice)        AS invoices,
           COUNT(DISTINCT customer_id)    AS customers
    FROM sales
    GROUP BY 1
)
SELECT country,
       revenue,
       invoices,
       customers,
       ROUND(100.0 * revenue / SUM(revenue) OVER (), 2)                    AS share_pct,
       ROUND(100.0 * SUM(revenue) OVER (ORDER BY revenue DESC
             ROWS UNBOUNDED PRECEDING) / SUM(revenue) OVER (), 1)          AS cumulative_pct,
       RANK() OVER (ORDER BY revenue DESC)                                  AS revenue_rank
FROM country
ORDER BY revenue DESC;
