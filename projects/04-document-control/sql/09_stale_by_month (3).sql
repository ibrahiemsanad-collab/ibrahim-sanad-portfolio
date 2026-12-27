-- Stale transmittals month by month: how many cover sheets carried a replaced revision.
WITH m AS (
    SELECT DATE_TRUNC('month', date) AS month,
           COUNT(DISTINCT transmittal_no)                                  AS transmittals,
           COUNT(DISTINCT CASE WHEN superseded THEN transmittal_no END)    AS stale_transmittals
    FROM transmittal_lines
    GROUP BY 1
)
SELECT STRFTIME(month, '%Y-%m')                                          AS month,
       transmittals,
       stale_transmittals,
       ROUND(100.0 * stale_transmittals / transmittals, 1)               AS stale_pct
FROM m
ORDER BY month;
