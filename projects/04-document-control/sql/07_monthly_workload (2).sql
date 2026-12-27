-- The register by month: what went out, what came back, and what came back late.
WITH m AS (
    SELECT DATE_TRUNC('month', date) AS month,
           COUNT(*)                  AS transmittals,
           SUM(doc_count)            AS documents_sent
    FROM trans
    GROUP BY 1
), r AS (
    SELECT DATE_TRUNC('month', issue_date)   AS month,
           COUNT(*)                          AS revisions_issued,
           SUM(CASE WHEN days_late > 0 THEN 1 ELSE 0 END) AS late_reviews,
           COUNT(*) FILTER (WHERE review_received IS NOT NULL) AS reviews_received
    FROM revisions_clean
    GROUP BY 1
)
SELECT STRFTIME(m.month, '%Y-%m')             AS month,
       m.transmittals,
       m.documents_sent,
       COALESCE(r.revisions_issued, 0)        AS revisions_issued,
       COALESCE(r.reviews_received, 0)        AS reviews_received,
       COALESCE(r.late_reviews, 0)            AS late_reviews
FROM m LEFT JOIN r USING (month)
ORDER BY m.month;
