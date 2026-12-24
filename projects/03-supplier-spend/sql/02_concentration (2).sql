-- How concentrated is the spend? HHI, top-N shares and how many suppliers it takes
-- to reach 80% of the money.
WITH s AS (
    SELECT vendor_id, spend,
           spend / SUM(spend) OVER () AS share
    FROM vendor_spend
), ranked AS (
    SELECT spend, share,
           ROW_NUMBER() OVER (ORDER BY spend DESC) AS rn,
           SUM(spend) OVER (ORDER BY spend DESC ROWS UNBOUNDED PRECEDING)
             / SUM(spend) OVER ()                   AS cumulative
    FROM s
)
SELECT (SELECT COUNT(*) FROM s)                                        AS suppliers,
       ROUND((SELECT SUM(spend) FROM s), 2)                            AS spend,
       ROUND(100 * (SELECT SUM(share * share) FROM s), 0)              AS hhi,
       ROUND(100 * MAX(CASE WHEN rn = 1 THEN share END), 1)            AS top1_pct,
       ROUND(100 * SUM(CASE WHEN rn <= 3 THEN share ELSE 0 END), 1)    AS top3_pct,
       ROUND(100 * SUM(CASE WHEN rn <= 5 THEN share ELSE 0 END), 1)    AS top5_pct,
       ROUND(100 * SUM(CASE WHEN rn <= 10 THEN share ELSE 0 END), 1)   AS top10_pct,
       MIN(CASE WHEN cumulative >= 0.8 THEN rn END)                    AS suppliers_to_80pct,
       ROUND(MAX(spend), 2)                                            AS largest_supplier_spend
FROM ranked;
