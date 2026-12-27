-- How many revisions each document needed, and what that cost.
WITH per_doc AS (
    SELECT doc_number,
           discipline,
           COUNT(*)                                                   AS revisions,
           SUM(CASE WHEN outcome = 'Rejected' THEN 1 ELSE 0 END)      AS rejections,
           SUM(CASE WHEN days_late > 0 THEN days_late ELSE 0 END)     AS late_days,
           MAX(issue_date)                                            AS last_issue,
           MAX(CASE WHEN outcome IN ('Approved', 'Approved with comments') THEN 1 ELSE 0 END) AS closed
    FROM revisions_clean
    GROUP BY 1, 2
)
SELECT revisions,
       COUNT(*)                                       AS documents,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS doc_pct,
       SUM(late_days)                                 AS late_days,
       ROUND(AVG(late_days), 1)                       AS avg_late_days
FROM per_doc
GROUP BY 1
ORDER BY 1;
