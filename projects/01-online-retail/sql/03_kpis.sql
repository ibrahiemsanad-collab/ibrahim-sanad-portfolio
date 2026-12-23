-- Headline numbers for the report page.
SELECT ROUND(SUM(quantity * price), 2)              AS revenue,
       COUNT(DISTINCT invoice)                      AS invoices,
       COUNT(DISTINCT customer_id)                  AS customers,
       COUNT(DISTINCT country)                      AS countries,
       SUM(quantity)                                AS units,
       ROUND(SUM(quantity * price)
             / COUNT(DISTINCT invoice), 2)          AS avg_invoice_value
FROM sales;
