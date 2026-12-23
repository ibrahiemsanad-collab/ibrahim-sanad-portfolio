-- Attainment by quarter of the year: does the shortfall follow the calendar?
-- The quota dates are not identical across reps, so the quarter is taken from the
-- month the period ends in: Feb/Mar = winter, May = spring, Aug = summer, Nov/Dec = autumn.
SELECT CASE
         WHEN EXTRACT(month FROM period_end) IN (11, 12) THEN 'Autumn (ends Nov-Dec)'
         WHEN EXTRACT(month FROM period_end) IN (2, 3)   THEN 'Winter (ends Feb-Mar)'
         WHEN EXTRACT(month FROM period_end) = 5         THEN 'Spring (ends May)'
         WHEN EXTRACT(month FROM period_end) = 8         THEN 'Summer (ends Aug)'
       END                                        AS quarter_of_year,
       COUNT(*)                                   AS rep_quarters,
       ROUND(SUM(revenue), 2)                     AS revenue,
       ROUND(SUM(quota), 2)                       AS quota,
       ROUND(100.0 * SUM(revenue) / SUM(quota), 1) AS attainment_pct,
       ROUND(MEDIAN(attainment_pct), 1)           AS median_rep_pct,
       SUM(CASE WHEN hit_quota THEN 1 ELSE 0 END) AS rep_quarters_hit
FROM rep_quarters
GROUP BY 1
ORDER BY attainment_pct DESC;
