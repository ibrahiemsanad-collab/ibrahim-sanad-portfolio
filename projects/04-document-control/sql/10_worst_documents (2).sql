-- The documents that took the most review time: where the delay actually sits.
WITH per_doc AS (
    SELECT doc_number,
           ANY_VALUE(title)                                            AS title,
           ANY_VALUE(discipline)                                       AS discipline,
           COUNT(*)                                                    AS revisions,
           SUM(CASE WHEN days_late > 0 THEN days_late ELSE 0 END)      AS late_days,
           SUM(CASE WHEN outcome = 'Rejected' THEN 1 ELSE 0 END)       AS rejections,
           ARG_MAX(outcome, rev_index)                                 AS status_at_close
    FROM revisions_clean
    GROUP BY 1
)
SELECT doc_number, title, discipline, revisions, rejections, late_days, status_at_close
FROM per_doc
ORDER BY late_days DESC, revisions DESC
LIMIT 15;
