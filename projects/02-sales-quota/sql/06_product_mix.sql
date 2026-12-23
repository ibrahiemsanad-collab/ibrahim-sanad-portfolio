-- Line-level revenue by product category and subcategory.
SELECT category,
       subcategory,
       ROUND(SUM(line_total), 2)                                  AS revenue,
       SUM(quantity)                                              AS units,
       ROUND(100.0 * SUM(line_total) / SUM(SUM(line_total)) OVER (), 2) AS share_pct
FROM order_lines
GROUP BY 1, 2
ORDER BY revenue DESC;
