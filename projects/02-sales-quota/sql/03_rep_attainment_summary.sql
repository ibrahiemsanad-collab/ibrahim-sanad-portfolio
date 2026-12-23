-- Rep-level rollup of the quota panel: periods covered, revenue, quota, attainment.
SELECT rep_id,
       any_value(rep_name)                                          AS rep_name,
       COUNT(*)                                                     AS periods,
       ROUND(SUM(revenue), 2)                                       AS revenue,
       ROUND(SUM(quota), 2)                                         AS quota,
       ROUND(100.0 * SUM(revenue) / SUM(quota), 1)                  AS attainment_pct,
       ROUND(MEDIAN(attainment_pct), 1)                             AS median_period_attainment_pct,
       MIN(attainment_pct)                                          AS worst_period_pct,
       MAX(attainment_pct)                                          AS best_period_pct,
       SUM(CASE WHEN hit_quota THEN 1 ELSE 0 END)                   AS periods_hit,
       ROUND(100.0 * SUM(CASE WHEN hit_quota THEN 1 ELSE 0 END) / COUNT(*), 1) AS hit_rate_pct
FROM rep_quarters
GROUP BY 1
ORDER BY attainment_pct DESC;
