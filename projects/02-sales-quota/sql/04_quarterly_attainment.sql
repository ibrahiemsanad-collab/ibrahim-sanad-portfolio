-- Team attainment per quota period: revenue, quota, how many reps hit it, and the
-- median rep. The mean is deliberately not reported: a handful of rep-quarters carry
-- quotas revised down to a few thousand, which makes their percentage meaningless.
SELECT period_end,
       COUNT(*)                                          AS reps,
       ROUND(SUM(revenue), 2)                            AS revenue,
       ROUND(SUM(quota), 2)                              AS quota,
       ROUND(100.0 * SUM(revenue) / SUM(quota), 1)       AS attainment_pct,
       SUM(CASE WHEN hit_quota THEN 1 ELSE 0 END)        AS reps_hit_quota,
       ROUND(MEDIAN(attainment_pct), 1)                  AS median_rep_pct
FROM rep_quarters
GROUP BY 1
ORDER BY 1;
