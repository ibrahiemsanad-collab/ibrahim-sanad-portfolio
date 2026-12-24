-- What the money is spent on.
-- `part_family` is derived from the product name because the product master leaves
-- 182 of the 211 purchased parts without a subcategory; the master category is kept
-- alongside it and is NULL for those parts.
SELECT part_family,
       COALESCE(category, 'not categorised in master') AS master_category,
       COUNT(DISTINCT vendor_id)                       AS suppliers,
       COUNT(DISTINCT product_id)                      AS products,
       ROUND(SUM(line_total), 2)                       AS spend,
       ROUND(100.0 * SUM(line_total) / SUM(SUM(line_total)) OVER (), 2) AS share_pct
FROM po_lines
WHERE status = 4
GROUP BY 1, 2
ORDER BY spend DESC;
