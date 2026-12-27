-- Whether the transmittals were acknowledged, by the way they were sent.
SELECT method,
       COUNT(*)                                                     AS transmittals,
       SUM(CASE WHEN acknowledged IS NOT NULL THEN 1 ELSE 0 END)    AS acknowledged,
       ROUND(100.0 * SUM(CASE WHEN acknowledged IS NOT NULL THEN 1 ELSE 0 END) / COUNT(*), 1) AS ack_pct,
       ROUND(AVG(ack_days), 1)                                      AS avg_ack_days,
       SUM(CASE WHEN acknowledged IS NULL THEN 1 ELSE 0 END)        AS never_acknowledged
FROM trans
GROUP BY 1
ORDER BY transmittals DESC;
