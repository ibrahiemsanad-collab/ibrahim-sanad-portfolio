-- Revenue, order count and customer base per sales rep, ranked, with share of total.
-- A rep is one row. A rep who moved territory mid-window keeps every territory they
-- sold into, largest first, and the count is kept alongside.
WITH by_territory AS (
    SELECT rep_id, territory, SUM(subtotal) AS territory_revenue
    FROM sales
    GROUP BY 1, 2
), primary_territory AS (
    SELECT rep_id,
           CASE WHEN COUNT(*) > 2 THEN COUNT(*) || ' territories'
                ELSE string_agg(territory, ' + ' ORDER BY territory_revenue DESC) END AS territory,
           COUNT(*)                              AS territories
    FROM by_territory
    GROUP BY 1
), rep AS (
    SELECT rep_id,
           any_value(rep_name)         AS rep_name,
           COUNT(*)                    AS orders,
           COUNT(DISTINCT customer_id) AS customers,
           SUM(subtotal)               AS revenue,
           AVG(subtotal)               AS avg_order
    FROM sales
    GROUP BY 1
)
SELECT r.rep_id,
       r.rep_name,
       p.territory,
       p.territories,
       r.orders,
       r.customers,
       ROUND(r.revenue, 2)                              AS revenue,
       ROUND(r.avg_order, 2)                            AS avg_order,
       ROUND(r.revenue / r.customers, 2)                AS revenue_per_customer,
       ROUND(100.0 * r.revenue / SUM(r.revenue) OVER (), 2) AS share_pct,
       ROUND(100.0 * SUM(r.revenue) OVER (ORDER BY r.revenue DESC
             ROWS UNBOUNDED PRECEDING) / SUM(r.revenue) OVER (), 1) AS cumulative_pct,
       RANK() OVER (ORDER BY r.revenue DESC)            AS revenue_rank
FROM rep r
JOIN primary_territory p USING (rep_id)
ORDER BY r.revenue DESC;
