-- Transmittal lines that went out carrying a revision that had already been replaced.
SELECT to_org,
       COUNT(*)                                              AS lines,
       SUM(CASE WHEN superseded THEN 1 ELSE 0 END)           AS stale_lines,
       ROUND(100.0 * SUM(CASE WHEN superseded THEN 1 ELSE 0 END) / COUNT(*), 2) AS stale_pct,
       COUNT(DISTINCT transmittal_no)                        AS transmittals
FROM transmittal_lines
GROUP BY 1
ORDER BY stale_lines DESC;
