-- Dependency at part level: how much spend sits on products with only one approved supplier.
WITH counts AS (
    SELECT product_id, COUNT(*) AS approved_vendors
    FROM product_vendor
    GROUP BY 1
), bought AS (
    SELECT product_id, ANY_VALUE(product) AS product, ANY_VALUE(category) AS category,
           ANY_VALUE(vendor) AS supplier, SUM(line_total) AS spend, SUM(order_qty) AS units
    FROM po_lines
    WHERE status = 4
    GROUP BY 1
)
SELECT c.approved_vendors,
       COUNT(*)                                                AS products,
       ROUND(SUM(b.spend), 2)                                  AS spend,
       ROUND(100.0 * SUM(b.spend) / SUM(SUM(b.spend)) OVER (), 1) AS share_pct
FROM bought b
JOIN counts c USING (product_id)
GROUP BY 1
ORDER BY 1;
