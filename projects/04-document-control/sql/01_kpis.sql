-- Headline numbers for the dashboard: how big the register is, how the reviews ran, and how
-- often control failed.
WITH reg AS (
    SELECT COUNT(*)                                AS documents,
           COUNT(DISTINCT discipline)              AS disciplines,
           SUM(CASE WHEN register_drift THEN 1 ELSE 0 END) AS register_drift
    FROM register_check
), rev AS (
    SELECT COUNT(*)                                                   AS revisions,
           COUNT(DISTINCT doc_number)                                 AS documents_revised,
           SUM(CASE WHEN review_received IS NOT NULL THEN 1 ELSE 0 END) AS reviews_closed,
           SUM(CASE WHEN review_received IS NULL THEN 1 ELSE 0 END)  AS reviews_open,
           SUM(CASE WHEN days_late > 0 THEN 1 ELSE 0 END)             AS late_reviews,
           SUM(CASE WHEN days_late > 0 THEN days_late ELSE 0 END)     AS late_days,
           SUM(CASE WHEN outcome = 'Rejected' THEN 1 ELSE 0 END)      AS rejected
    FROM revisions_clean
), tr AS (
    SELECT COUNT(*)                                                     AS transmittals,
           SUM(CASE WHEN acknowledged IS NOT NULL THEN 1 ELSE 0 END)    AS acknowledged,
           ROUND(AVG(ack_days), 1)                                      AS avg_ack_days,
           MIN(date)                                                    AS first_transmittal,
           MAX(date)                                                    AS last_transmittal
    FROM trans
), ln AS (
    SELECT COUNT(*)                                        AS transmittal_lines,
           SUM(CASE WHEN superseded THEN 1 ELSE 0 END)     AS stale_lines,
           COUNT(DISTINCT CASE WHEN superseded THEN transmittal_no END) AS transmittals_with_stale
    FROM lines
), churn AS (
    SELECT COUNT(*) FILTER (WHERE n > 1) AS docs_revised_more_than_once,
           COUNT(*) FILTER (WHERE n >= 4) AS docs_at_four_plus
    FROM (SELECT doc_number, COUNT(*) AS n FROM revisions_clean GROUP BY 1)
)
SELECT reg.documents,
       reg.disciplines,
       rev.revisions,
       ROUND(rev.revisions * 1.0 / reg.documents, 2)                    AS revisions_per_document,
       tr.transmittals,
       ln.transmittal_lines,
       ROUND(ln.transmittal_lines * 1.0 / tr.transmittals, 1)           AS docs_per_transmittal,
       rev.reviews_closed,
       rev.reviews_open,
       ROUND(100.0 * rev.late_reviews / rev.reviews_closed, 1)          AS late_review_pct,
       ROUND(1.0 * rev.late_days / NULLIF(rev.late_reviews, 0), 1)      AS avg_days_late,
       rev.late_days,
       ROUND(100.0 * rev.rejected / rev.revisions, 1)                   AS rejected_pct,
       ln.stale_lines,
       ROUND(100.0 * ln.stale_lines / ln.transmittal_lines, 2)          AS stale_line_pct,
       ln.transmittals_with_stale,
       ROUND(100.0 * ln.transmittals_with_stale / tr.transmittals, 1)   AS stale_transmittal_pct,
       reg.register_drift,
       ROUND(100.0 * reg.register_drift / reg.documents, 1)             AS register_drift_pct,
       ROUND(100.0 * tr.acknowledged / tr.transmittals, 1)              AS acknowledged_pct,
       tr.avg_ack_days,
       STRFTIME(tr.first_transmittal, '%d %B %Y')                       AS first_transmittal,
       STRFTIME(tr.last_transmittal, '%d %B %Y')                        AS last_transmittal,
       churn.docs_revised_more_than_once,
       churn.docs_at_four_plus
FROM reg, rev, tr, ln, churn;
