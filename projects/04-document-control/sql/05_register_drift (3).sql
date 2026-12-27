-- Documents where the register's current revision is not the latest one in the revision log.
SELECT discipline,
       COUNT(*)                                              AS documents,
       SUM(CASE WHEN register_drift THEN 1 ELSE 0 END)       AS drift_docs,
       ROUND(100.0 * SUM(CASE WHEN register_drift THEN 1 ELSE 0 END) / COUNT(*), 1) AS drift_pct
FROM register_check
GROUP BY 1
ORDER BY drift_docs DESC;
