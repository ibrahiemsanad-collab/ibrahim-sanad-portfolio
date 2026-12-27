-- Where every document stood at the register cut-off, and what was still open.
WITH last_rev AS (
    SELECT doc_number, discipline, rev, outcome, issue_date,
           ROW_NUMBER() OVER (PARTITION BY doc_number ORDER BY rev_index DESC) AS rn
    FROM revisions_clean
)
SELECT discipline,
       COUNT(*)                                                                    AS documents,
       SUM(CASE WHEN outcome = 'Approved' THEN 1 ELSE 0 END)                        AS approved,
       SUM(CASE WHEN outcome = 'Approved with comments' THEN 1 ELSE 0 END)          AS approved_with_comments,
       SUM(CASE WHEN outcome IN ('Rejected', 'Revise and resubmit') THEN 1 ELSE 0 END) AS not_approved,
       SUM(CASE WHEN outcome = 'Under review' THEN 1 ELSE 0 END)                    AS under_review,
       ROUND(100.0 * SUM(CASE WHEN outcome IN ('Approved', 'Approved with comments') THEN 1 ELSE 0 END)
             / COUNT(*), 1)                                                        AS approved_pct
FROM last_rev
WHERE rn = 1
GROUP BY 1
ORDER BY documents DESC;
