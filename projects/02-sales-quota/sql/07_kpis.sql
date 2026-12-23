-- Headline numbers for the dashboard, all from the same cleaned tables.
WITH rep AS (
    SELECT COUNT(DISTINCT rep_id)       AS reps,
           COUNT(DISTINCT customer_id)  AS customers,
           COUNT(*)                     AS orders,
           SUM(subtotal)                AS revenue,
           AVG(subtotal)                AS avg_order
    FROM sales
), att AS (
    SELECT SUM(revenue) AS panel_revenue,
           SUM(quota)   AS panel_quota,
           COUNT(*)     AS rep_quarters,
           SUM(CASE WHEN hit_quota THEN 1 ELSE 0 END) AS rep_quarters_hit
    FROM rep_quarters
), conc AS (
    SELECT SUM(CASE WHEN rn <= 3 THEN revenue ELSE 0 END) / SUM(revenue) AS top3_share
    FROM (SELECT revenue, ROW_NUMBER() OVER (ORDER BY revenue DESC) AS rn
          FROM (SELECT SUM(subtotal) AS revenue FROM sales GROUP BY rep_id))
), channel AS (
    SELECT SUM(subtotal) FILTER (WHERE salesperson_id IS NOT NULL) AS rep_revenue,
           SUM(subtotal) FILTER (WHERE salesperson_id IS NULL)     AS online_revenue,
           SUM(subtotal)                                           AS total_revenue
    FROM order_header
)
SELECT rep.reps,
       rep.customers,
       rep.orders,
       ROUND(rep.revenue, 2)                                      AS revenue,
       ROUND(rep.avg_order, 2)                                    AS avg_order,
       ROUND(100.0 * att.panel_revenue / att.panel_quota, 1)       AS attainment_pct,
       att.rep_quarters,
       att.rep_quarters_hit,
       ROUND(100.0 * att.rep_quarters_hit / att.rep_quarters, 1)   AS hit_rate_pct,
       ROUND(100.0 * conc.top3_share, 1)                           AS top3_share_pct,
       ROUND(channel.rep_revenue, 2)                               AS rep_revenue,
       ROUND(channel.online_revenue, 2)                            AS online_revenue,
       ROUND(channel.total_revenue, 2)                             AS total_revenue,
       ROUND(100.0 * channel.rep_revenue / channel.total_revenue, 1) AS rep_channel_share_pct
FROM rep, att, conc, channel;
