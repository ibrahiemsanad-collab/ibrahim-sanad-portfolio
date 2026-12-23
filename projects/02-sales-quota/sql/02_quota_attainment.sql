-- One row per rep per quota period: revenue against the quota in force.
-- The period rule (windows between a rep's own quota dates, 80-100 days) and the
-- join to orders live in the rep_quarters view, so every query shares one definition.
SELECT rep_id,
       rep_name,
       period_start,
       period_end,
       ROUND(quota, 2)     AS quota,
       ROUND(revenue, 2)   AS revenue,
       orders,
       attainment_pct,
       hit_quota
FROM rep_quarters
ORDER BY period_end, revenue DESC;
