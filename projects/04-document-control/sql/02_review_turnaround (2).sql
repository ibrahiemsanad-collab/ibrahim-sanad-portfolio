-- How long a review actually took against the allowance in the register, by discipline.
-- The allowance is the review period the project set for that document type.
SELECT discipline,
       COUNT(*)                                                        AS reviews,
       ROUND(AVG(turnaround_days), 1)                                  AS avg_turnaround_days,
       ROUND(MEDIAN(turnaround_days), 1)                               AS median_turnaround_days,
       ROUND(AVG(DATE_DIFF('day', issue_date, review_due)), 0)         AS allowance_days,
       SUM(CASE WHEN days_late > 0 THEN 1 ELSE 0 END)                  AS late_reviews,
       ROUND(100.0 * SUM(CASE WHEN days_late > 0 THEN 1 ELSE 0 END) / COUNT(*), 1) AS late_pct,
       ROUND(AVG(CASE WHEN days_late > 0 THEN days_late END), 1)       AS avg_days_late,
       SUM(CASE WHEN days_late > 0 THEN days_late ELSE 0 END)          AS late_days,
       ROUND(100.0 * SUM(CASE WHEN outcome = 'Rejected' THEN 1 ELSE 0 END) / COUNT(*), 1) AS rejected_pct
FROM review_events
GROUP BY 1
ORDER BY late_days DESC;
