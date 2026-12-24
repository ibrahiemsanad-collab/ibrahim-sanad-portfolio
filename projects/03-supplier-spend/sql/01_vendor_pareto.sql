-- Spend per supplier, ranked, with the Pareto cumulative share.
-- Complete purchase orders only (status 4): see build_dataset.py for the rule.
SELECT vendor_id,
       vendor,
       orders,
       lines,
       products,
       ROUND(spend, 2)                                            AS spend,
       ROUND(100.0 * spend / SUM(spend) OVER (), 2)               AS share_pct,
       ROUND(100.0 * SUM(spend) OVER (ORDER BY spend DESC
             ROWS UNBOUNDED PRECEDING) / SUM(spend) OVER (), 1)   AS cumulative_pct,
       RANK() OVER (ORDER BY spend DESC)                          AS spend_rank,
       ROUND(spend / orders, 2)                                   AS avg_order_value,
       ROUND(100.0 * rejected_units / NULLIF(units, 0), 2)        AS rejected_pct
FROM vendor_spend
ORDER BY spend DESC;
