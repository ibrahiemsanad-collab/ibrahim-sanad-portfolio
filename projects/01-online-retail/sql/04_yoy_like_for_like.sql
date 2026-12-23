-- 2011 stops on 9 December, so a plain year-on-year total would flatter 2010.
-- Compare the same calendar window in both years instead.
WITH window_sales AS (
    SELECT YEAR(invoice_date) AS yr,
           SUM(quantity * price) AS revenue
    FROM sales
    WHERE invoice_date >= DATE '2010-01-01'          -- 2009 is only December, not a year to compare
      AND ((MONTH(invoice_date) < 12)
           OR (MONTH(invoice_date) = 12 AND DAY(invoice_date) <= 9))
    GROUP BY 1
)
SELECT yr, revenue,
       LAG(revenue) OVER (ORDER BY yr)                     AS prev_year,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY yr))
             / NULLIF(LAG(revenue) OVER (ORDER BY yr), 0), 1) AS yoy_pct
FROM window_sales
ORDER BY yr;
